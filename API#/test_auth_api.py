"""API-тесты авторизации YouGile."""
import allure
import pytest

from yougile_api import YougileApi
from config import INVALID_TOKEN, WRONG_PASSWORD, Settings

pytestmark = pytest.mark.api


@allure.feature("API: авторизация")
@allure.story("Получение ключа")
@allure.title("Ключ API выдаётся по верным логину и паролю")
def test_create_key_with_valid_credentials(
    anonymous_client: YougileApi,
    settings: Settings,
) -> None:
    with allure.step("Запросить ключ с верными данными"):
        response = anonymous_client.create_key(
            settings.login,
            settings.password,
            settings.company_id,
        )

    with allure.step("Проверить статус 201 и наличие ключа"):
        assert response.status_code == 201
        key = response.json().get("key")
        assert isinstance(key, str) and key, "В ответе нет ключа"

    with allure.step("Удалить созданный ключ"):
        anonymous_client.delete_key(key)


@pytest.mark.negative
@allure.feature("API: авторизация")
@allure.story("Получение ключа")
@allure.title("Ключ API не выдаётся при неверном пароле")
def test_create_key_with_wrong_password(
    anonymous_client: YougileApi,
    settings: Settings,
) -> None:
    with allure.step("Запросить ключ с неверным паролем"):
        response = anonymous_client.create_key(
            settings.login,
            WRONG_PASSWORD,
            settings.company_id,
        )

    with allure.step("Проверить статус 401 и отсутствие ключа"):
        assert response.status_code == 401
        assert "key" not in response.json(), "Ключ выдан при неверном пароле"


@pytest.mark.negative
@allure.feature("API: авторизация")
@allure.story("Доступ по ключу")
@allure.title("Запрос с невалидным ключом отклоняется")
def test_get_boards_with_invalid_token(settings: Settings) -> None:
    client = YougileApi(settings.api_url, INVALID_TOKEN, settings.timeout)

    with allure.step("Запросить список досок с невалидным ключом"):
        response = client.get_boards()

    with allure.step("Проверить статус 401"):
        assert response.status_code == 401
