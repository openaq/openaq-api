import importlib
import sys
import warnings

from starlette import status


def test_unprocessable_log_uses_unprocessable_content_status():
    sys.modules.pop("openaq_api.models.logging", None)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        module = importlib.import_module("openaq_api.models.logging")

    deprecated = [
        str(item.message)
        for item in caught
        if "HTTP_422_UNPROCESSABLE_ENTITY" in str(item.message)
    ]
    assert deprecated == []
    assert (
        module.UnprocessableEntityLog.model_fields["http_code"].default
        == status.HTTP_422_UNPROCESSABLE_CONTENT
    )
