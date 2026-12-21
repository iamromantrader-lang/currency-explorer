# Проверка публичных API

## Этап 7: ручная приёмка пользователя

По отчёту пользователя ручная приёмка завершена: 8 PASS, 0 FAIL. Скриншоты подтверждены пользователем, но файлы скриншотов в репозитории отсутствуют.

| № | Проверка | Результат |
| ---: | --- | --- |
| 1 | Запуск приложения | PASS |
| 2 | GET к Fake Store и получение JSON | PASS |
| 3 | Информация об Италии | PASS |
| 4 | Ссылка на изображение Dog CEO | PASS |
| 5 | Неверный ввод `9` и `abc` | PASS |
| 6 | Обработка HTTP 404 | PASS |
| 7 | Корректный выход | PASS |
| 8 | Запросы через браузер к Countries.dev, Dog CEO и Fake Store | PASS |

Техническая приёмка: PASS. Автоматические тесты: 76 PASS, 0 FAIL. Результаты ручной приёмки записаны на основании отчёта пользователя, без повторного запуска этих восьми проверок.

## Этап 5: интерактивное меню

21.12.2026 выполнен реальный запуск `main.py` из проектной `.venv` с последовательностью ввода: GET `https://fakestoreapi.com/products/1`, GET `https://httpbin.org/get`, страны `Italy` и `RU`, случайная собака, страна `ZZ`, GET `https://httpbin.org/status/404`, выход `0`. Fake Store вернул товар с названием `Fjallraven - Foldsack No. 1 Backpack, Fits 15 Laptops`; httpbin вернул `url=https://httpbin.org/get`; страны вывели `Italy` и `Russian Federation`. Dog CEO вернул ссылку `https://images.dog.ceo/breeds/poodle-standard/n02113799_1532.jpg`. Для `ZZ` показано «Страна не найдена.», для HTTP 404 показано сообщение с кодом и URL. После каждой операции меню отображалось снова, `0` завершил программу. В консоли CP1251 площадь России вывелась с `км^2` без сбоя кодировки.

## Этап 3: рабочий API стран и HTTP-клиент

Проверено 21.12.2026 из проектной `.venv` через `requests==2.32.3`, `timeout=10`, стандартная проверка TLS включена. Сервис [countries.dev](https://countries.dev/docs) доступен без ключа. По [документации `/alpha/{code}`](https://countries.dev/docs/api/alpha) базовый адрес `https://countries.dev`, без префикса `/api` или `/v1`. [Маршрут `/name/{name}`](https://countries.dev/docs/api/name) возвращает массив: запрос `/name/Italy` дал HTTP 200 и массив из одного объекта.

| URL | HTTP | Content-Type | Проверенные поля |
| --- | ---: | --- | --- |
| [Италия](https://countries.dev/alpha/IT) | 200 | `application/json` | `name=Italy`, `capital=Rome`, `population=59554023`, `area=301336`, `region=Europe`, `currencies[0].code=EUR`, `languages[0].name=Italian` |
| [Япония](https://countries.dev/alpha/JP) | 200 | `application/json` | `name=Japan`, `capital=Tokyo`, `population=125836021`, `area=377930`, `region=Asia`, `currencies[0].code=JPY`, `languages[0].name=Japanese` |
| [Бразилия](https://countries.dev/alpha/BR) | 200 | `application/json` | `name=Brazil`, `capital=Brasília`, `population=212559409`, `area=8515767`, `region=Americas`, `currencies[0].code=BRL`, `languages[0].name=Portuguese` |
| [Несуществующий код](https://countries.dev/alpha/ZZ) | 404 | `text/plain;charset=UTF-8` | Тело: `Country not found`. Это не JSON. Клиент выдаёт `Ошибка HTTP 404` до разбора тела. |

`countries.dev` выбран вместо REST Countries, поскольку исходные запросы к REST Countries возвращали JSON с `countries.version_deprecated` вместо данных о стране. После реализации `http_client.py` отдельно выполнены реальные запросы через его функции: `get("https://countries.dev/alpha/IT")["name"]` вернул `Italy`; `get("https://httpbin.org/get", params={"demo": "api-explorer"})["args"]` вернул `{"demo": "api-explorer"}`; `post("https://httpbin.org/post", data={"demo": "api-explorer"})["json"]` вернул `{"demo": "api-explorer"}`. Оба запроса к httpbin получили HTTP 200 при проверке через `requests` ранее. Клиент использует стандартную проверку TLS и тайм-аут 10 секунд.

## Предыдущая проверка API

## Этап 2: программная проверка API

На этапе 2 запросы из таблицы выполнялись программно. Для `POST` нужен API-клиент: адресная строка браузера отправляет `GET`. Запросы к REST Countries v3 перенаправлялись на устаревший API и не возвращали сведения о странах. На этапе 3 рабочим источником данных выбран `countries.dev`; его маршрут и формат ответа приведены выше.

Проверка выполнена 21.12.2026 из проектной `.venv` через `requests==2.32.3`. Для каждого запроса использованы `timeout=10` и стандартная проверка TLS-сертификата (`verify=True`). Код приложения не использовался.

| Метод | URL для ручной проверки | Фактический HTTP-статус | Content-Type | Структура и ключевые поля ответа |
| --- | --- | ---: | --- | --- |
| GET | [Italy](https://restcountries.com/v3.1/name/Italy) | 200 | `application/json` | Объект: `success=false`, `data=null`, `errors[0].code=countries.version_deprecated`. Сведений о стране нет. |
| GET | [Japan](https://restcountries.com/v3.1/name/Japan) | 200 | `application/json` | Такой же объект с ошибкой `countries.version_deprecated`. Сведений о стране нет. |
| GET | [Brazil](https://restcountries.com/v3.1/name/Brazil) | 200 | `application/json` | Такой же объект с ошибкой `countries.version_deprecated`. Сведений о стране нет. |
| GET | [Случайная собака](https://dog.ceo/api/breeds/image/random) | 200 | `application/json` | Объект: `status="success"`, `message` содержит URL изображения. В проверке получен `https://images.dog.ceo/breeds/kelpie/n02105412_3031.jpg`. |
| GET | [Товар 1](https://fakestoreapi.com/products/1) | 200 | `application/json; charset=utf-8` | Объект: `id=1`, `title="Fjallraven - Foldsack No. 1 Backpack, Fits 15 Laptops"`, `price=109.95`, `category="men's clothing"`, `image` содержит URL изображения. |
| GET | [httpbin GET](https://httpbin.org/get) | 200 | `application/json` | Объект: `args={}`, `headers`, `origin`, `url="https://httpbin.org/get"`. |
| GET | [httpbin 404](https://httpbin.org/status/404) | 404 | `text/html; charset=utf-8` | Пустое тело, JSON отсутствует. |
| GET | [httpbin 500](https://httpbin.org/status/500) | 500 | `text/html; charset=utf-8` | Пустое тело, JSON отсутствует. |
| POST | [httpbin POST](https://httpbin.org/post) | 200 | `application/json` | Объект: `args={}`, `headers`, `json={"demo":"api-explorer","purpose":"connectivity-check"}`, `url="https://httpbin.org/post"`. |

### REST Countries

Все три исходных URL перенаправились на `https://files-03.restcountries.com/countries.00/legacy.json`. Итоговое тело каждого ответа: объект размером 313 байт с ключами `success`, `data`, `errors`. Сообщение ошибки: `This API version has been deprecated. Please visit https://restcountries.com/docs/countries/legacy-api-deprecation to migrate to our new version (v5).` Поля `name`, `capital`, `population`, `area`, `region`, `currencies`, `languages` отсутствуют для Италии, Японии и Бразилии. HTTP 200 в этом случае не означает успешное получение данных.

### Локальная среда

`py -0p` нашел самостоятельный Python 3.13 в пользовательском каталоге установки. Из него создана проектная `.venv`, установлены только пакеты из существующего `requirements.txt`: `requests==2.32.3`, `colorama==0.4.6`, `pytest==8.3.4`. Проверка импорта прошла, `pip check` вывел `No broken requirements found.` В `sys.base_prefix`, `sys.path` и `.venv/pyvenv.cfg` путей LibreOffice нет.

## Этап 4: проверка модуля стран

Проверено 21.12.2026 из проектной `.venv` через `country_info.fetch_country` и `extract_country`. Все запросы выполнялись по HTTPS с тайм-аутом 10 секунд через `http_client.get`, без API-ключа.

| Ввод | Результат модуля |
| --- | --- |
| `IT` | Italy; Rome; 59 554 023 чел.; 301 336 км²; Europe; EUR (Euro); Italian |
| `JP` | Japan; Tokyo; 125 836 021 чел.; 377 930 км²; Asia; JPY (Japanese yen); Japanese |
| `BR` | Brazil; Brasília; 212 559 409 чел.; 8 515 767 км²; Americas; BRL (Brazilian real); Portuguese |
| `RU` | Russian Federation; Moscow; 144 104 080 чел.; 17 124 442 км²; Europe; RUB (Russian ruble); Russian |
| `ZZ` | HTTP 404 преобразован в «Страна не найдена.» |
| `Italy` | Поиск через `/name/Italy` вернул данные Italy |

Консольная среда с кодировкой CP1251 не может напечатать символ `²`; `show_country` в такой среде выводит `км^2`. Возвращаемые значения функций сохраняют `км²` независимо от кодировки терминала.
