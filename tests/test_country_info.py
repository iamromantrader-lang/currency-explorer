from unittest.mock import patch
import io

import pytest
from colorama import Fore, Style

import country_info


COUNTRY = {
    "name": "Italy", "capital": ["Rome", "Milan"], "population": 59554023,
    "area": 301336, "region": "Europe",
    "currencies": [{"code": "EUR", "name": "Euro"}, {"code": "USD", "name": "US Dollar"}],
    "languages": [{"name": "Italian"}, {"name": "German"}],
}


@pytest.mark.parametrize("query,url", [
    (" it ", "https://countries.dev/alpha/IT"),
    ("jP", "https://countries.dev/alpha/JP"),
    (" Italy ", "https://countries.dev/name/Italy"),
])
def test_fetch_normalizes_query_and_selects_route(query, url):
    with patch.object(country_info.http_client, "get", return_value=COUNTRY) as get:
        assert country_info.fetch_country(query) == COUNTRY
    get.assert_called_once_with(url)


@pytest.mark.parametrize("query", ["", "   ", "I", "IT/JP", "123", None])
def test_fetch_rejects_invalid_input_without_network(query):
    with patch.object(country_info.http_client, "get") as get:
        with pytest.raises(ValueError, match="(?i)стран"):
            country_info.fetch_country(query)
    get.assert_not_called()


def test_fetch_name_returns_first_match():
    with patch.object(country_info.http_client, "get", return_value=[COUNTRY]):
        assert country_info.fetch_country("Italy") == COUNTRY


def test_fetch_reports_missing_country_in_russian():
    with patch.object(country_info.http_client, "get", side_effect=RuntimeError("Ошибка HTTP 404")):
        with pytest.raises(ValueError, match="не найдена"):
            country_info.fetch_country("ZZ")


@pytest.mark.parametrize("payload", [{"success": False, "errors": [{"code": "bad"}]},
                                        ["wrong"], {"error": "missing"}])
def test_fetch_rejects_business_errors_and_unexpected_json(payload):
    with patch.object(country_info.http_client, "get", return_value=payload):
        with pytest.raises(ValueError, match="(?i)данн|ошиб"):
            country_info.fetch_country("IT")


def test_extract_handles_multiple_values_and_missing_fields():
    info = country_info.extract_country(COUNTRY)
    assert info == {
        "name": "Italy", "capital": "Rome, Milan", "population": "59 554 023 чел.",
        "area": "301 336 км²", "region": "Europe", "currencies": "EUR (Euro), USD (US Dollar)",
        "languages": "Italian, German",
    }
    missing = country_info.extract_country({"name": "X", "capital": [], "population": None,
                                            "area": "", "currencies": [], "languages": []})
    assert all(value == "Нет данных" for key, value in missing.items() if key != "name")


def test_format_uses_colors_and_resets_each_line():
    output = country_info.format_country(country_info.extract_country(COUNTRY))
    assert Fore.GREEN in output and Fore.CYAN in output
    assert "59 554 023 чел." in output and "301 336 км²" in output
    assert output.count(Style.RESET_ALL) >= 7


def test_display_marks_missing_values_yellow_and_errors_red(capsys):
    with patch.object(country_info, "fetch_country", return_value={"name": "X"}):
        country_info.show_country("X")
    assert Fore.YELLOW in capsys.readouterr().out
    with patch.object(country_info, "fetch_country", side_effect=ValueError("Страна не найдена")):
        country_info.show_country("ZZ")
    output = capsys.readouterr().out
    assert Fore.RED in output and "Страна не найдена" in output and Style.RESET_ALL in output


@pytest.mark.parametrize("message", ["Ошибка соединения с сервером", "Превышено время ожидания ответа"])
def test_network_errors_are_shown_in_russian(message, capsys):
    with patch.object(country_info.http_client, "get", side_effect=RuntimeError(message)):
        country_info.show_country("IT")
    output = capsys.readouterr().out
    assert message in output and Fore.RED in output and Style.RESET_ALL in output


def test_display_initializes_windows_colors(capsys):
    with patch.object(country_info, "just_fix_windows_console") as initialize:
        with patch.object(country_info, "fetch_country", return_value={"name": "Italy"}):
            country_info.show_country("IT")
    initialize.assert_called_once_with()


def test_display_falls_back_to_ascii_area_unit_on_cp1251():
    output = io.BytesIO()
    stream = io.TextIOWrapper(output, encoding="cp1251")
    with patch.object(country_info, "just_fix_windows_console"), \
         patch.object(country_info, "fetch_country", return_value=COUNTRY), \
         patch.object(country_info.sys, "stdout", stream):
        country_info.show_country("IT")
    stream.flush()
    assert "301 336 км^2" in output.getvalue().decode("cp1251")
