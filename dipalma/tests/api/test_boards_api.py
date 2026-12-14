"""API-тесты досок и колонок (запросы 05-07 коллекции Postman)."""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi

pytestmark = pytest.mark.api


@allure.feature("API: доски")
@allure.story("Создание доски")
@allure.title("Доска создаётся в проекте")
def test_create_board(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    title = f"API board {uuid4().hex[:8]}"

    with allure.step("POST /boards"):
        response = api_client.create_board(title, project["id"])

    with allure.step("Проверить статус 201 и id доски"):
        assert response.status_code == 201, response.text
        board_id = response.json().get("id")
        assert board_id, "В ответе нет id доски"

    with allure.step("GET /boards/{id}: доска сохранена в проекте"):
        saved = api_client.get_board(board_id)
        assert saved.status_code == 200, saved.text
        body = saved.json()
        assert body["title"] == title
        assert body["projectId"] == project["id"]


@allure.feature("API: колонки")
@allure.story("Создание колонки")
@allure.title("Колонка создаётся на доске с цветом {color}")
@pytest.mark.parametrize("color", [1, 16], ids=["min_color", "max_color"])
def test_create_column(
    api_client: YougileApi,
    board_id: str,
    color: int,
) -> None:
    title = f"API column {uuid4().hex[:8]}"

    with allure.step(f"POST /columns с цветом {color}"):
        response = api_client.create_column(title, board_id, color)

    with allure.step("Проверить статус 201 и id колонки"):
        assert response.status_code == 201, response.text
        column_id = response.json().get("id")
        assert column_id, "В ответе нет id колонки"

    with allure.step("GET /columns/{id}: колонка сохранена"):
        saved = api_client.get_column(column_id)
        assert saved.status_code == 200, saved.text
        body = saved.json()
        assert body["title"] == title
        assert body["boardId"] == board_id
        assert body["color"] == color
