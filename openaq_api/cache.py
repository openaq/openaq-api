import asyncio
import functools
import gzip
import hashlib
import inspect
import logging
from collections.abc import Callable

import orjson
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from redis.exceptions import RedisError
from starlette.responses import Response

from pydantic import BaseModel

logger = logging.getLogger("cache")

LOCK_TTL = 30
COLD_WAIT = 5.0
POLL_INTERVAL = 0.1


def build_key(request: Request, prefix: str) -> str:
    # sort params so ?a=1&b=2 and ?b=2&a=1 match in the cache key
    params = sorted(request.query_params.multi_items())
    raw = request.url.path + "?" + "&".join(f"{k}={v}" for k, v in params)
    return f"{prefix}:{hashlib.sha256(raw.encode()).hexdigest()}"


def respond(body_gzip: bytes, status: str, request: Request) -> Response:
    headers = {"X-OpenAQ-Cache": status, "Vary": "Accept-Encoding"}
    if "gzip" in request.headers.get("accept-encoding", "").lower():
        headers["Content-Encoding"] = "gzip"
        content = body_gzip
    else:
        content = gzip.decompress(body_gzip)
    return Response(content=content, media_type="application/json", headers=headers)


def cached(
    *,
    response_model: type[BaseModel],
    ttl: int = 300,
    stale_ttl: int = 900,
    prefix: str = "cache",
    max_entry_bytes: int = 2_000_000,
) -> Callable:
    """Cache an endpoint JSON response in Redis.

    ttl: seconds a response is fresh
    stale_ttl: extra seconds a stale copy may be served during a refresh
    max_entry_bytes: compressed responses larger than this are never stored
    """

    def decorator(func: Callable) -> Callable:
        if "request" not in inspect.signature(func).parameters:
            raise TypeError(f"@cached endpoint {func.__name__} needs a `request: Request` parameter")

        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            request: Request = kwargs["request"]
            redis = request.app.cache_redis
            if redis is None:
                return await func(*args, **kwargs)

            key = build_key(request, prefix)
            lock_key = f"{key}:lock"

            try:
                body, remaining = await redis.pipeline().get(key).ttl(key).execute()
                if body is not None and remaining > stale_ttl:
                    return respond(body, "HIT", request)
                got_lock = await redis.set(lock_key, b"1", nx=True, ex=LOCK_TTL)
            except RedisError as e:
                logger.warning(f"cache unavailable for {key}: {e}")
                return await func(*args, **kwargs)

            if body is not None and not got_lock:
                return respond(body, "STALE", request)

            if not got_lock:
                try:
                    for _ in range(int(COLD_WAIT / POLL_INTERVAL)):
                        await asyncio.sleep(POLL_INTERVAL)
                        if filled := await redis.get(key):
                            return respond(filled, "HIT", request)
                except RedisError:
                    pass

            try:
                result = await func(*args, **kwargs)
                if isinstance(result, BaseModel):
                    result = result.model_dump()
                payload = response_model.model_validate(result).model_dump(mode="json", by_alias=True)
                body_gzip = gzip.compress(orjson.dumps(payload), compresslevel=6)
                if len(body_gzip) <= max_entry_bytes:
                    try:
                        await redis.set(key, body_gzip, ex=ttl + stale_ttl)
                    except RedisError as e:
                        logger.warning(f"cache write failed for {key}: {e}")
                return respond(body_gzip, "REFRESH" if body is not None else "MISS", request)
            except Exception:
                if body is not None:
                    logger.exception(f"refresh failed for {key}, serving stale")
                    return respond(body, "STALE", request)
                raise
            finally:
                if got_lock:
                    try:
                        await redis.delete(lock_key)
                    except RedisError as e:
                        logger.warning(f"cache unlock failed for {key}: {e}")

        return wrapper

    return decorator
