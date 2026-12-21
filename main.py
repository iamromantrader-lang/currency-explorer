"""Консольное меню API Explorer."""

import json

from colorama import Fore, Style, just_fix_windows_console

import country_info
import dog_info
import http_client


def main():
    """Показывать меню до выхода пользователя."""
    just_fix_windows_console()
    while True:
        print(f"\n{Fore.GREEN}API EXPLORER v1.0{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'-' * 24}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}1{Style.RESET_ALL}. Произвольный GET-запрос JSON")
        print(f"{Fore.CYAN}2{Style.RESET_ALL}. Информация о стране")
        print(f"{Fore.CYAN}3{Style.RESET_ALL}. Случайная собака")
        print(f"{Fore.CYAN}0{Style.RESET_ALL}. Выход")
        try:
            choice = input("Выберите пункт: ").strip()
            if choice == "0":
                print(f"{Fore.GREEN}Выход.{Style.RESET_ALL}")
                return
            if choice == "1":
                url = input("Введите URL: ").strip()
                if not url:
                    print(f"{Fore.YELLOW}Укажите URL.{Style.RESET_ALL}")
                    continue
                try:
                    result = http_client.get(url)
                    print(f"{Fore.GREEN}{json.dumps(result, ensure_ascii=False, indent=2)}{Style.RESET_ALL}")
                except RuntimeError as exc:
                    print(f"{Fore.RED}{exc}{Style.RESET_ALL}")
            elif choice == "2":
                query = input("Введите страну или код ISO: ").strip()
                if query:
                    country_info.show_country(query)
                else:
                    print(f"{Fore.YELLOW}Укажите страну или код ISO.{Style.RESET_ALL}")
            elif choice == "3":
                dog_info.show_dog()
            else:
                print(f"{Fore.YELLOW}Неизвестный пункт меню.{Style.RESET_ALL}")
        except (KeyboardInterrupt, EOFError):
            print(f"\n{Fore.YELLOW}Выход.{Style.RESET_ALL}")
            return


if __name__ == "__main__":
    main()
