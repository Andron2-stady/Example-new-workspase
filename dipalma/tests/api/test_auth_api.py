"""API-тесты авторизации (запросы 01, 15-17 коллекции Postman)."""
import allure
import pytest

from api.yougile_api import YougileApi, json_or_empty
from config import INVALID_TOKEN, UNKNOWN_EMAIL, WRONG_PASSWORD, Settings

pytestmark = pytest.mark.api


def build_key_payload(case: str, settings: Settings) -> dict[str, str]:
    """Тело запроса ключа для негативного сценария."""
    payload = {
        "login": settings.login,
        "password": settings.password,
        "companyId": settings.company_id,
    }
    if case == "wrong_password":
        payload["password"] = WRONG_PASSWORD
    elif case == "unknown_login":
        payload["login"] = UNKNOWN_EMAIL
        payload["password"] = WRONG_PASSWORD
    elif case == "missing_company_id":
        del payload["companyId"]
    return payload


@allure.feature("API: авторизация")
@allure.story("Получение ключа")
@allure.title("Ключ API выдаётся по верным логину, паролю и companyId")
def test_create_key_with_valid_credentials(
    anonymous_client: YougileApi,
    settings: Settings,
) -> None:
    with allure.step("POST /auth/keys с верными данными"):
        response = anonymous_client.create_key(
            settings.login,
            settings.password,
            settings.company_id,
        )
    key = json_or_empty(response).get("key")

    try:
        with allure.step("Проверить статус 201"):
            assert response.status_code == 201, response.text

        with allure.step("Проверить, что в ответе непустой ключ"):
            assert isinstance(key, str) and key, "В ответе нет ключа"
    finally:
        if key:
            with allure.step("Удалить созданный ключ"):
                anonymous_client.delete_key(str(key))


@pytest.mark.negative
@allure.feature("API: авторизация")
@allure.story("Получение ключа")
@allure.title("Ключ API не выдаётся при неверных данных: {case}")
@pytest.mark.parametrize(
    "case",
    ["wrong_password", "unknown_login", "missing_company_id"],
)
def test_create_key_with_invalid_data(
    anonymous_client: YougileApi,
    settings: Settings,
    case: str,
) -> None:
    payload = build_key_payload(case, settings)

    with allure.step(f"POST /auth/keys с неверными данными ({case})"):
        response = anonymous_client.create_key_raw(payload)
    body = json_or_empty(response)

    try:
        with allure.step("Проверить ошибку клиента 4xx"):
            assert 400 <= response.status_code < 500, (
                f"Ожидалась ошибка 4xx, получен {response.status_code}"
            )

        with allure.step("Проверить, что ключ не выдан"):
            assert "key" not in body, "Ключ выдан при неверных данных"
    finally:
        if body.get("key"):
            anonymous_client.delete_key(str(body["key"]))


@pytest.mark.negative
@allure.feature("API: авторизация")
@allure.story("Доступ по ключу")
@allure.title("Запрос без валидного ключа отклоняется: {token_case}")
@pytest.mark.parametrize(
    ("token_case", "token"),
    [("invalid_token", INVALID_TOKEN), ("no_token", "")],
    ids=["invalid_token", "no_token"],
)
def test_get_boards_without_valid_token(
    settings: Settings,
    token_case: str,
    token: str,
) -> None:
    client = YougileApi(settings.api_url, token, settings.timeout)

    with allure.step(f"GET /boards ({token_case})"):
        response = client.get_boards()

    with allure.step("Проверить статус 401"):
        assert response.status_code == 401, response.text

    with allure.step("Проверить, что данные не возвращены"):
        assert "content" not in json_or_empty(response)
