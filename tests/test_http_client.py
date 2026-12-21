from unittest.mock import Mock, patch

import pytest
import requests

import http_client


@pytest.mark.parametrize(
    ("method", "kwargs", "request_kwargs"),
    [
        ("get", {"params": {"q": "Italy"}, "timeout": 4}, {"params": {"q": "Italy"}, "timeout": 4}),
        ("post", {"data": {"name": "Italy"}, "timeout": 5}, {"json": {"name": "Italy"}, "timeout": 5}),
        ("get", {}, {"params": None, "timeout": 10}),
        ("post", {}, {"json": None, "timeout": 10}),
    ],
)
def test_success_returns_json_and_passes_options(method, kwargs, request_kwargs):
    response = Mock()
    response.json.return_value = {"ok": True}
    with patch.object(http_client.requests, method, return_value=response) as request:
        result = getattr(http_client, method)("https://example.test/data", **kwargs)
    assert result == {"ok": True}
    request.assert_called_once_with("https://example.test/data", **request_kwargs)
    response.raise_for_status.assert_called_once_with()


@pytest.mark.parametrize("method", ["get", "post"])
@pytest.mark.parametrize(
    ("error", "word"),
    [
        (requests.Timeout("slow"), "время"),
        (requests.ConnectionError("offline"), "соединен"),
        (requests.exceptions.InvalidURL("bad"), "адрес"),
        (requests.exceptions.MissingSchema("missing"), "адрес"),
        (requests.exceptions.InvalidSchema("invalid"), "адрес"),
    ],
)
def test_transport_errors_have_russian_messages(method, error, word):
    with patch.object(http_client.requests, method, side_effect=error):
        with pytest.raises(RuntimeError, match=word):
            getattr(http_client, method)("https://example.test")


@pytest.mark.parametrize("method", ["get", "post"])
@pytest.mark.parametrize("status", [400, 401, 403, 404, 429, 500, 503])
def test_http_errors_include_status(method, status):
    response = Mock(status_code=status)
    response.raise_for_status.side_effect = requests.HTTPError(response=response)
    with patch.object(http_client.requests, method, return_value=response):
        with pytest.raises(RuntimeError, match=f"HTTP {status}"):
            getattr(http_client, method)("https://example.test")


@pytest.mark.parametrize("method", ["get", "post"])
@pytest.mark.parametrize("payload", [None, "", [], {}])
def test_empty_json_is_rejected(method, payload):
    response = Mock()
    response.json.return_value = payload
    with patch.object(http_client.requests, method, return_value=response):
        with pytest.raises(RuntimeError, match="Пустой JSON"):
            getattr(http_client, method)("https://example.test")


@pytest.mark.parametrize("method", ["get", "post"])
def test_invalid_json_is_reported(method):
    response = Mock()
    response.json.side_effect = requests.exceptions.JSONDecodeError("bad", "x", 0)
    with patch.object(http_client.requests, method, return_value=response):
        with pytest.raises(RuntimeError, match="JSON"):
            getattr(http_client, method)("https://example.test")


@pytest.mark.parametrize("method", ["get", "post"])
def test_empty_response_body_is_reported(method):
    response = Mock(text="")
    response.json.side_effect = requests.exceptions.JSONDecodeError("empty", "", 0)
    with patch.object(http_client.requests, method, return_value=response):
        with pytest.raises(RuntimeError, match="Пустой ответ"):
            getattr(http_client, method)("https://example.test")
