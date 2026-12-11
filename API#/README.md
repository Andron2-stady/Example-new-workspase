# Автотесты YouGile

Дипломный проект: автоматизация тестирования системы управления проектами
[YouGile](https://ru.yougile.com) — API-тесты (REST API v2) и UI-тесты.

## Стек

- Python 3.10+
- pytest
- Requests — API-тесты
- Selenium — UI-тесты
- Allure — отчёты


## Установка

```bash
git clone <ссылка на репозиторий>
cd <папка проекта>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Настройка

Скопируйте `.env.example` в `.env` и укажите свои данные:

| Переменная           | Значение                                   |
|----------------------|--------------------------------------------|
| `YOUGILE_API_URL`    | адрес API, по умолчанию `https://ru.yougile.com/api-v2` |
| `YOUGILE_LOGIN`      | логин (e-mail) в YouGile                   |
| `YOUGILE_PASSWORD`   | пароль                                     |
| `YOUGILE_COMPANY_ID` | id компании                                |
| `API_TIMEOUT`        | тайм-аут запроса в секундах                |

Файл `.env` добавлен в `.gitignore` и в репозиторий не попадает.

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

## Особенности

- Тесты независимы: каждый создаёт свои данные (проект, доску, колонку,
  задачу) и удаляет их после себя.
- Ключ API создаётся один раз на прогон и удаляется после него.
- В YouGile действует лимит запросов в минуту: при ответе 429 клиент
  автоматически повторяет запрос.
