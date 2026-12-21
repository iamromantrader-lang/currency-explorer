"""Сведения о стране через публичный API countries.dev."""

import sys
from urllib.parse import quote

from colorama import Fore, Style, just_fix_windows_console

import http_client


BASE_URL = "https://countries.dev"
MISSING = "Нет данных"


def fetch_country(query):
    """Получить страну по коду ISO или названию."""
    if not isinstance(query, str):
        raise ValueError("Укажите код или название страны.")
    query = " ".join(query.split())
    if len(query) < 2 or not all(char.isalpha() or char in " -'" for char in query):
        raise ValueError("Укажите корректный код или название страны.")

    is_code = query.isascii() and query.isalpha() and len(query) in (2, 3)
    path = f"alpha/{query.upper()}" if is_code else f"name/{quote(query.title())}"
    try:
        data = http_client.get(f"{BASE_URL}/{path}")
    except RuntimeError as exc:
        if "HTTP 404" in str(exc):
            raise ValueError("Страна не найдена.") from exc
        raise

    if isinstance(data, list):
        data = data[0] if data else None
    if not isinstance(data, dict) or data.get("success") is False or data.get("error") or data.get("errors"):
        raise ValueError("Ошибка данных API: сведения о стране недоступны.")
    if not data.get("name"):
        raise ValueError("Ошибка данных API: сведения о стране недоступны.")
    return data


def extract_country(data):
    """Привести поля ответа к значениям для показа."""
    def value(item):
        return str(item).strip() if item is not None and str(item).strip() else MISSING

    def names(items, key):
        if isinstance(items, str):
            return value(items)
        if not isinstance(items, list):
            return MISSING
        values = [value(item.get(key) if isinstance(item, dict) else item) for item in items]
        return ", ".join(item for item in values if item != MISSING) or MISSING

    currencies = data.get("currencies")
    if isinstance(currencies, list):
        currencies = [
            f"{item['code']} ({item['name']})"
            if isinstance(item, dict) and item.get("code") and item.get("name")
            else value(item.get("code") or item.get("name")) if isinstance(item, dict) else value(item)
            for item in currencies
        ]
    else:
        currencies = []

    def measure(key, suffix):
        number = data.get(key)
        return f"{number:,}".replace(",", " ") + suffix if isinstance(number, (int, float)) and not isinstance(number, bool) else MISSING

    return {
        "name": value(data.get("name")),
        "capital": names(data.get("capital"), "name"),
        "population": measure("population", " чел."),
        "area": measure("area", " км²"),
        "region": value(data.get("region")),
        "currencies": ", ".join(item for item in currencies if item != MISSING) or MISSING,
        "languages": names(data.get("languages"), "name"),
    }


def format_country(info):
    """Сформировать цветной блок сведений с восстановлением цвета терминала."""
    labels = {
        "capital": "Столица", "population": "Население", "area": "Площадь",
        "region": "Регион", "currencies": "Валюты", "languages": "Языки",
    }
    lines = [f"{Fore.GREEN}{info['name']}{Style.RESET_ALL}"]
    for key, label in labels.items():
        color = Fore.YELLOW if info[key] == MISSING else Fore.WHITE
        lines.append(f"{Fore.CYAN}{label}: {Style.RESET_ALL}{color}{info[key]}{Style.RESET_ALL}")
    return "\n".join(lines)


def show_country(query):
    """Вывести сведения или понятную ошибку."""
    just_fix_windows_console()
    try:
        output = format_country(extract_country(fetch_country(query)))
        try:
            "²".encode(sys.stdout.encoding or "utf-8")
        except UnicodeEncodeError:
            output = output.replace("км²", "км^2")
        print(output)
    except (ValueError, RuntimeError) as exc:
        print(f"{Fore.RED}{exc}{Style.RESET_ALL}")
