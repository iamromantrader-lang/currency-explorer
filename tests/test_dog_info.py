from unittest.mock import patch

import pytest
from colorama import Fore, Style

import dog_info


def test_fetch_dog_returns_image_link():
    payload = {"status": "success", "message": "https://images.dog.ceo/dog.jpg"}
    with patch.object(dog_info.http_client, "get", return_value=payload) as get:
        assert dog_info.fetch_dog() == payload["message"]
    get.assert_called_once_with("https://dog.ceo/api/breeds/image/random")


@pytest.mark.parametrize("payload", [
    {"status": "error", "message": "No dog"},
    {"status": "success"},
    {"status": "success", "message": "ftp://example.com/dog.jpg"},
    {"status": "success", "message": "https://"},
    {"status": "success", "message": "https://:80/dog.jpg"},
    {"status": "success", "message": "https://example.com"},
    {"status": "success", "message": "https://[bad"},
    {"status": "success", "message": 42},
    ["https://example.com/dog.jpg"],
])
def test_fetch_dog_rejects_bad_response(payload):
    with patch.object(dog_info.http_client, "get", return_value=payload):
        with pytest.raises(ValueError, match="собак|API"):
            dog_info.fetch_dog()


def test_show_dog_prints_link_and_network_error(capsys):
    with patch.object(dog_info, "fetch_dog", return_value="https://example.com/dog.jpg"):
        dog_info.show_dog()
    assert "https://example.com/dog.jpg" in capsys.readouterr().out
    with patch.object(dog_info, "fetch_dog", side_effect=RuntimeError("Ошибка HTTP 500")):
        dog_info.show_dog()
    output = capsys.readouterr().out
    assert Fore.RED in output and "Ошибка HTTP 500" in output and Style.RESET_ALL in output
