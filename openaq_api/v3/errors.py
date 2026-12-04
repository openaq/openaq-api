import http
from functools import cache

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .queries import QueryBaseModel

DATE_ERROR_TYPES = {
    "datetime_parsing",
    "datetime_from_date_parsing",
    "datetime_type",
    "date_parsing",
    "date_from_datetime_parsing",
    "date_from_datetime_inexact",
    "date_type",
}

TEMPLATES = {
    "missing": "{value} is required.",
    "int_parsing": "{value} must be a whole number.",
    "int_from_float": "{value} must be a whole number, not a decimal.",
    "bool_parsing": "{value} must be true or false.",
    "greater_than": "{value} must be greater than {gt}.",
    "greater_than_equal": "{value} must be {ge} or greater.",
    "less_than": "{value} must be less than {lt}.",
    "less_than_equal": "{value} must be {le} or less.",
    "enum": "{value} must be one of: {expected}.",
    "string_too_short": "{value} cannot be empty.",
    "string_pattern_mismatch": "{value} is not in the expected format.",
}


@cache
def param_examples() -> dict[str, list]:
    """Collect `examples` from every QueryBaseModel class."""

    examples, stack = {}, [QueryBaseModel]
    while stack:
        cls = stack.pop()
        stack.extend(cls.__subclasses__())
        for name, field in cls.model_fields.items():
            if field.examples:
                examples.setdefault(field.alias or name, field.examples)
    return examples


def describe(error: dict) -> dict:
    loc = [p for p in error["loc"] if p not in ("query", "path", "body")]
    param = loc[0] if loc and isinstance(loc[0], str) else None
    index = next((p for p in loc[1:] if isinstance(p, int)), None)

    if param is None:
        subject = "The request"
    elif index is not None:
        subject = f"Item {index + 1} in '{param}'"
    else:
        subject = f"'{param}'"

    etype = error["type"]
    ctx = {k: v for k, v in (error.get("ctx") or {}).items() if k != "error"}

    if etype in DATE_ERROR_TYPES:
        code = "invalid_date"
        message = f"{subject} must be an ISO-8601 date or datetime, e.g. 2026-01-01 or 2026-01-01T14:42:02-07:00."
    elif etype in TEMPLATES:
        code = etype
        try:
            message = TEMPLATES[etype].format(subject=subject, **ctx)
        except KeyError, IndexError:
            message = f"{subject}: {error['msg']}"
    else:
        code = etype
        message = error["msg"].removeprefix("Value error, ")

    item = {"parameter": param, "code": code, "message": message}
    if etype != "missing" and error.get("input") is not None:
        item["received"] = str(error["input"])
    if param and param in param_examples():
        item["examples"] = param_examples()[param]
    return item


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    seen, errors = set(), []
    for raw in exc.errors():
        item = describe(raw)
        key = (item["parameter"], item["code"], item["message"])
        if key not in seen:  # merges duplicate datetime|date union errors
            seen.add(key)
            errors.append(item)

    message = (
        errors[0]["message"]
        if len(errors) == 1
        else f"There are {len(errors)} problems with your request."
    )
    return JSONResponse(
        status_code=422,
        content={
            "status": 422,
            "error": "invalid_parameters",
            "message": message,
            "errors": errors,
        },
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    phrase = http.HTTPStatus(exc.status_code).phrase
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.status_code,
            "error": phrase.lower().replace(" ", "_"),
            "message": exc.detail if isinstance(exc.detail, str) else phrase,
        },
        headers=getattr(exc, "headers", None),
    )
