"""Пять API-тестов YouGile: ключ, проект, доска, задача.

Тест описывает, что проверяем.
Как устроен HTTP-запрос, знает только YougileApi.
"""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi
from config import WRONG_PASSWORD, Settings


def unique(prefix: str) -> str:
    """Уникальное название, чтобы тесты не мешали друг другу."""
    return f"{prefix} {uuid4().hex[:8]}"

pytestmark = pytest.mark.api


@allure.feature("API")
@allure.title("Верные логин и пароль возвращают ключ")
def test_create_key_when_credentials_valid_then_key_returned(
    anonymous_client: YougileApi,
    settings: Settings,
    created_keys: list[str],
) -> None:
    """Ключ выдаётся и выглядит как непустая строка."""
    response = anonymous_client.create_key(
        settings.login,
        settings.password,
        settings.company_id,
    )
    key = response.json().get("key")
    if isinstance(key, str) and key:
        created_keys.append(key)

    assert response.status_code == 201, (
        f"Ключ не выдан: {response.status_code} {response.text}"
    )
    assert isinstance(key, str) and key, "В ответе нет ключа"


@allure.feature("API")
@pytest.mark.negative
@allure.title("Неверный пароль не выдаёт ключ")
def test_create_key_when_password_wrong_then_status_401(
    anonymous_client: YougileApi,
    settings: Settings,
) -> None:
    """Чужой пароль отклоняется, поле key в ответе не появляется."""
    response = anonymous_client.create_key(
        settings.login,
        WRONG_PASSWORD,
        settings.company_id,
    )

    assert response.status_code == 401, (
        f"Ожидали отказ 401, получили {response.status_code} {response.text}"
    )
    assert "key" not in response.json(), "Ключ выдан при неверном пароле"


@allure.feature("API")
@allure.title("Проект создаётся и в ответе есть id")
def test_create_project_when_title_given_then_id_returned(
    api_client: YougileApi,
    user_id: str,
    project_ids: list[str],
) -> None:
    """Создание проекта возвращает 201 и id."""
    title = unique("Autotest project")

    response = api_client.create_project(title, {user_id: "admin"})
    project_id = response.json().get("id")
    if isinstance(project_id, str) and project_id:
        project_ids.append(project_id)

    assert response.status_code == 201, (
        f"Проект не создан: {response.status_code} {response.text}"
    )
    assert project_id, "В ответе нет id проекта"


@allure.feature("API")
@allure.title("Доска создаётся внутри проекта")
def test_create_board_when_project_exists_then_id_returned(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    """У новой доски есть id. Доска удалится вместе с проектом."""
    title = unique("Autotest board")

    response = api_client.create_board(title, project["id"])

    assert response.status_code == 201, (
        f"Доска не создана: {response.status_code} {response.text}"
    )
    assert response.json().get("id"), "В ответе нет id доски"


@allure.feature("API")
@allure.title("Задача создаётся в колонке")
def test_create_task_when_column_exists_then_id_returned(
    api_client: YougileApi,
    column: dict[str, str],
) -> None:
    """У новой задачи есть id. Задача удалится вместе с проектом."""
    title = unique("Autotest task")

    response = api_client.create_task(
        {"title": title, "columnId": column["id"]},
    )

    assert response.status_code == 201, (
        f"Задача не создана: {response.status_code} {response.text}"
    )
    assert response.json().get("id"), "В ответе нет id задачи"
