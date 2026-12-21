"""Ссылка на случайное изображение собаки из Dog CEO API."""

from urllib.parse import urlsplit

from colorama import Fore, Style, just_fix_windows_console

import http_client


URL = "https://dog.ceo/api/breeds/image/random"


def fetch_dog():
    """Получить и проверить ссылку на изображение собаки."""
    data = http_client.get(URL)
    if not isinstance(data, dict) or data.get("status") != "success":
        raise ValueError("Ошибка API: не удалось получить изображение собаки.")
    link = data.get("message")
    if not isinstance(link, str):
        raise ValueError("Ошибка данных API: ссылка на изображение собаки отсутствует.")
    try:
        parsed = urlsplit(link)
        valid = parsed.scheme in ("http", "https") and parsed.hostname and parsed.path not in ("", "/")
    except ValueError:
        valid = False
    if not valid or any(c.isspace() for c in link):
        raise ValueError("Ошибка данных API: некорректная ссылка на изображение собаки.")
    return link


def show_dog():
    """Вывести ссылку или понятную ошибку."""
    just_fix_windows_console()
    try:
        print(f"{Fore.GREEN}Изображение собаки: {fetch_dog()}{Style.RESET_ALL}")
    except (ValueError, RuntimeError) as exc:
        print(f"{Fore.RED}{exc}{Style.RESET_ALL}")
