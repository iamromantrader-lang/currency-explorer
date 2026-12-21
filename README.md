# API Explorer

Консольный проект для изучения внешних API. Доступны произвольный GET-запрос JSON, сведения о стране и ссылка на случайное изображение собаки.

## Технологии и структура

Python 3.13, `requests` для HTTP-запросов, `colorama` для цветного вывода и `pytest` для тестов. Зависимости зафиксированы в `requirements.txt`.

- `main.py`: консольное меню.
- `http_client.py`: общие GET и POST запросы с обработкой ошибок.
- `country_info.py`: получение и вывод данных о странах.
- `dog_info.py`: получение ссылки на изображение собаки.
- `tests/`: автоматические тесты; `docs/api_checks.md`: результаты ручной проверки API.

## Установка

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Меню

`1` принимает URL и печатает ответ GET как форматированный JSON. `2` принимает название страны или код ISO. `3` печатает ссылку на случайное изображение собаки из [Dog CEO](https://dog.ceo/dog-api/). `0` завершает программу. После каждого запроса меню появляется снова. Изображение не скачивается и браузер не открывается. Все API доступны без ключа.

## Страны

`country_info.fetch_country(query)` получает объект страны из [countries.dev](https://countries.dev/docs) по двух- или трехбуквенному коду ISO либо названию. Пробелы в начале и конце удаляются, код приводится к верхнему регистру. `extract_country(data)` готовит поля, `format_country(info)` возвращает цветной текст, `show_country(query)` печатает сведения или ошибку. API не требует ключа.

`countries.dev` заменил REST Countries: проверенные адреса REST Countries возвращали сообщение `countries.version_deprecated` вместо данных о стране. Подробности и результаты запросов приведены в [docs/api_checks.md](docs/api_checks.md).

```python
from country_info import show_country

show_country(" it ")
show_country("Italy")
```

Выводятся название, столица, население, площадь, регион, валюты и языки. Пропущенные поля обозначаются «Нет данных». Числа разделяются пробелами и имеют единицы измерения. Названия из API остаются на языке источника. Зеленым показано название, желтым пропущенные значения, красным ошибки.

## HTTP-клиент

`http_client.get(url, params=None, timeout=10)` и `http_client.post(url, data=None, timeout=10)` возвращают JSON. Ошибки соединения, тайм-аута, HTTP и JSON преобразуются в русские сообщения. Пример:

```python
from http_client import get

italy = get("https://countries.dev/alpha/IT")
print(italy["name"])
```

Для проверки GET можно использовать [HTTPBin](https://httpbin.org/get) и [Fake Store API](https://fakestoreapi.com/products/1). POST доступен через модуль, но не через меню:

```python
from http_client import post

response = post("https://httpbin.org/post", data={"demo": "api-explorer"})
print(response["json"])
```

## Проверка

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Mock-тесты не используют интернет. Результаты реальных запросов описаны в [docs/api_checks.md](docs/api_checks.md). В консоли CP1251 площадь отображается с единицей `км^2`, в UTF-8 с `км²`. Поиск страны по названию использует первое совпадение из ответа API.
