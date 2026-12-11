"""API-тесты досок и колонок YouGile."""
from uuid import uuid4

import allure
import pytest

from yougile_api import YougileApi

pytestmark = pytest.mark.api


@allure.feature("API: доски и колонки")
@allure.story("Создание доски")
@allure.title("Доска создаётся в проекте")
def test_create_board(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    title = f"Autotest board {uuid4().hex[:8]}"

    with allure.step("Создать доску в проекте"):
        response = api_client.create_board(title, project["id"])

    with allure.step("Проверить статус 201 и id доски"):
        assert response.status_code == 201, response.text
        assert response.json().get("id"), "В ответе нет id доски"


@allure.feature("API: доски и колонки")
@allure.story("Создание колонки")
@allure.title("Колонка создаётся на доске")
def test_create_column(api_client: YougileApi, board_id: str) -> None:
    title = f"Autotest column {uuid4().hex[:8]}"

    with allure.step("Создать колонку на доске"):
        response = api_client.create_column(title, board_id)

    with allure.step("Проверить статус 201 и id колонки"):
        assert response.status_code == 201, response.text
        assert response.json().get("id"), "В ответе нет id колонки"
