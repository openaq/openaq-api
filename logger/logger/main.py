import asyncio
import base64
import gzip
import os

import asyncpg
import orjson

_loop = asyncio.new_event_loop()
_conn: asyncpg.Connection | None = None



async def get_conn() -> asyncpg.Connection:
    global _conn
    if _conn is None or _conn.is_closed():
        _conn = await asyncpg.connect(
            host=os.environ["DATABASE_HOST"],
            port=int(os.environ.get("DATABASE_PORT", "6432")),
            user=os.environ["DATABASE_WRITE_USER"],
            password=os.environ["DATABASE_WRITE_PASSWORD"],
            database=os.environ["DATABASE_DB"],
            timeout=10,
        )
    return _conn


async def process(event: dict) -> int:
    data = orjson.loads(gzip.decompress(base64.b64decode(event["awslogs"]["data"])))
    if data["messageType"] != "DATA_MESSAGE":
        return 0

    rows = []
    for e in data["logEvents"]:
        try:
            rows.append(orjson.loads(e["message"]))
        except orjson.JSONDecodeError:
            continue

    if not rows:
        return 0
    query = """
        INSERT INTO api_logs (api_key, status_code, endpoint, params, agent, counter, timing, rate_limiter, ip_address)
        SELECT api_key, http_code, path, params_obj, user_agent, counter, timing, rate_limiter, ip
        fROM jsonb_to_recordset($1::jsonb) AS x(
            api_key      text,
            http_code    int,
            path         text,
            params_obj   jsonb,
            user_agent   text,
            counter      int,
            timing       float8,
            rate_limiter text,
            ip           text
        )
    """
    conn = await get_conn()
    await conn.execute(query, orjson.dumps(rows).decode())
    return len(rows)


def handler(event, context):
    rows = _loop.run_until_complete(process(event))
    return {"written": rows}
