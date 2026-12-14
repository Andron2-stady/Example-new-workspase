# Автотесты YouGile

Дипломный проект:

 автоматизация тестирования системы управления проектами
[YouGile](https://ru.yougile.com): API-тесты (REST API v2) и UI-тесты.

Страница проекта в Yonote: <[(https://biolab.yonote.ru/share/8e595f63-2c7b-42fa-8a39-9e6e9ed73ef3)]>

```
## Стек

- Python 3.10+
- pytest
- Requests — API-тесты
- Selenium — UI-тесты (Page Object, явные ожидания `WebDriverWait`)
- Allure — отчёты

## Структура проекта

```
├── api/
│   └── yougile_api.py        # клиент REST API YouGile
├── pages/
│   ├── locators.py           # все локаторы UI
│   ├── base_page.py          # базовый Page Object, явные ожидания
│   ├── auth.py               # страница входа
│   └── main.py               # проекты, доски, колонки, задачи
├── tests/
│   ├── api/                  # API-тесты
│   │   ├── test_auth_api.py
│   │   ├── test_projects_api.py
│   │   ├── test_boards_api.py
│   │   └── test_tasks_api.py
│   └── ui/                   # UI-тесты
│       ├── test_auth_ui.py
│       ├── test_projects_ui.py
│       ├── test_tasks_ui.py
│       └── test_columns_ui.py
├── config.py                 # чтение настроек из .env / окружения
├── conftest.py               # фикстуры
├── pytest.ini                # настройки pytest и маркеры
├── setup.cfg                 # настройки flake8
├── requirements.txt
├── .env.example              # образец файла с учётными данными
└── README.md
```

## Установка

```bash
git clone <ссылка на репозиторий>
cd <папка проекта>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Нужен установленный Google Chrome. Драйвер скачивается автоматически
(Selenium Manager), класть chromedriver в проект не нужно.

## Настройка

Скопируйте `.env.example` в `.env` и заполните:

| Переменная           | Значение                                  |
|----------------------|-------------------------------------------|
| `YOUGILE_API_URL`    | адрес API                                 |
| `YOUGILE_UI_URL`     | адрес веб-интерфейса                      |
| `YOUGILE_LOGIN`      | e-mail в YouGile                          |
| `YOUGILE_PASSWORD`   | пароль                                    |
| `YOUGILE_COMPANY_ID` | id компании                               |
| `API_TIMEOUT`        | тайм-аут запроса API, с                   |
| `UI_TIMEOUT`         | тайм-аут явных ожиданий UI, с             |
| `HEADLESS`           | `true` — браузер без окна                 |
Скопируйте `.env.example` в `.env` и укажите свои данные          |

Файл `.env` в `.gitignore` и в репозиторий не попадает.

## Запуск тестов

```bash
pytest                 # все тесты
pytest -m api          # только API-тесты
pytest -m ui           # только UI-тесты
pytest -m negative     # только негативные проверки
```

## Отчёт Allure

Результаты сохраняются в папку `allure-results` при каждом запуске.
Для просмотра отчёта нужен установленный
[Allure CLI](https://allurereport.org/docs/install/):

```bash
allure serve allure-results
```

При падении UI-теста к отчёту прикладывается скриншот.

## Проверка стиля

```bash
pip install flake8
flake8
```

## Особенности

- Тесты независимы: проект, доска, колонки и задачи для каждого теста
  создаются через API и удаляются после него. UI проверяет только
  действие из тест-кейса.
- Результат UI-действий дополнительно проверяется через API.
- В YouGile действует лимит запросов в минуту: при ответе 429 клиент
  автоматически повторяет запрос.
