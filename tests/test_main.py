from unittest.mock import patch

from colorama import Fore, Style

import main


def test_menu_dispatches_get_country_dog_and_exit(capsys):
    answers = iter(["1", "https://example.com", "2", "Italy", "3", "0"])
    with patch("builtins.input", side_effect=lambda _: next(answers)), \
         patch.object(main.http_client, "get", return_value={"name": "Тест"}) as get, \
         patch.object(main.country_info, "show_country") as country, \
         patch.object(main.dog_info, "show_dog") as dog:
        main.main()
    get.assert_called_once_with("https://example.com")
    country.assert_called_once_with("Italy")
    dog.assert_called_once_with()
    output = capsys.readouterr().out
    assert '"name": "Тест"' in output and output.count("API EXPLORER v1.0") == 4
    assert f"{Fore.CYAN}1{Style.RESET_ALL}" in output
    assert f"{Fore.YELLOW}{'-' * 24}{Style.RESET_ALL}" in output


def test_menu_handles_blank_invalid_and_http_error(capsys):
    with patch("builtins.input", side_effect=["", "9", "1", "https://example.com", "0"]), \
         patch.object(main.http_client, "get", side_effect=RuntimeError("Ошибка HTTP 404")):
        main.main()
    output = capsys.readouterr().out
    assert "Ошибка HTTP 404" in output and Fore.RED in output and Style.RESET_ALL in output
    assert output.count("API EXPLORER v1.0") == 4


def test_menu_handles_empty_url_and_country(capsys):
    with patch("builtins.input", side_effect=["1", " ", "2", " ", "0"]), \
         patch.object(main.http_client, "get") as get, \
         patch.object(main.country_info, "show_country") as country:
        main.main()
    get.assert_not_called()
    country.assert_not_called()
    assert Fore.YELLOW in capsys.readouterr().out


def test_menu_exits_on_interrupt_and_eof(capsys):
    for error in (KeyboardInterrupt, EOFError):
        with patch("builtins.input", side_effect=error):
            main.main()
    assert "Выход" in capsys.readouterr().out
