"""API-тесты задач (запросы 08-14, 18-19 коллекции Postman)."""
from typing import Any
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi, json_or_empty

pytestmark = pytest.mark.api


@allure.feature("API: задачи")
@allure.story("Создание задачи")
@allure.title("Задача создаётся в колонке с обязательными полями")
def test_create_task(api_client: YougileApi, column_id: str) -> None:
    title = f"API task {uuid4().hex[:8]}"

    with allure.step("POST /tasks с title и columnId"):
        response = api_client.create_task(
            {"title": title, "columnId": column_id},
        )

    with allure.step("Проверить статус 201 и id задачи"):
        assert response.status_code == 201, response.text
        task_id = response.json().get("id")
        assert task_id, "В ответе нет id задачи"

    with allure.step("GET /tasks/{id}: задача сохранена в колонке"):
        saved = api_client.get_task(task_id)
        assert saved.status_code == 200, saved.text
        body = saved.json()
        assert body["title"] == title
        assert body["columnId"] == column_id


@allure.feature("API: задачи")
@allure.story("Список задач")
@allure.title("Список задач колонки содержит созданную задачу")
def test_get_task_list_of_column(
    api_client: YougileApi,
    task: dict[str, str],
) -> None:
    with allure.step("GET /task-list?columnId=..."):
        response = api_client.get_task_list(task["column_id"])

    with allure.step("Проверить статус 200 и массив в content"):
        assert response.status_code == 200, response.text
        content = response.json().get("content")
        assert isinstance(content, list), "Поле content не массив"

    with allure.step("Проверить, что задача есть в списке"):
        assert task["id"] in [item["id"] for item in content]


@allure.feature("API: задачи")
@allure.story("Перемещение задачи")
@allure.title("Задача перемещается в другую колонку")
def test_move_task_to_another_column(
    api_client: YougileApi,
    task: dict[str, str],
    second_column: dict[str, str],
) -> None:
    with allure.step("PUT /tasks/{id} с columnId колонки B"):
        response = api_client.update_task(
            task["id"],
            {"columnId": second_column["id"]},
        )

    with allure.step("Проверить статус 200"):
        assert response.status_code == 200, response.text

    with allure.step("GET /tasks/{id}: задача в колонке B"):
        body = api_client.get_task(task["id"]).json()
        assert body["columnId"] == second_column["id"]

    with allure.step("Проверить списки задач колонок A и B"):
        assert task["id"] in api_client.get_task_ids(second_column["id"])
        assert task["id"] not in api_client.get_task_ids(task["column_id"])


@allure.feature("API: задачи")
@allure.story("Редактирование задачи")
@allure.title("Поле задачи обновляется: {field}")
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "Задача обновлена через API"),
        ("description", "Новое описание задачи"),
        ("completed", True),
    ],
    ids=["title", "description", "completed"],
)
def test_update_task(
    api_client: YougileApi,
    task: dict[str, str],
    field: str,
    value: Any,
) -> None:
    with allure.step(f"PUT /tasks/{{id}} с полем {field}"):
        response = api_client.update_task(task["id"], {field: value})

    with allure.step("Проверить статус 200"):
        assert response.status_code == 200, response.text

    with allure.step(f"GET /tasks/{{id}}: поле {field} сохранено"):
        body = api_client.get_task(task["id"]).json()
        assert body.get(field) == value


@allure.feature("API: задачи")
@allure.story("Удаление задачи")
@allure.title("Задача удаляется и пропадает из колонки")
def test_delete_task(api_client: YougileApi, task: dict[str, str]) -> None:
    with allure.step("PUT /tasks/{id} с deleted=true"):
        response = api_client.delete_task(task["id"])

    with allure.step("Проверить статус 200"):
        assert response.status_code == 200, response.text

    with allure.step("Проверить, что задача помечена удалённой"):
        assert api_client.is_task_deleted(task["id"])

    with allure.step("Проверить, что задачи нет в колонке"):
        assert task["id"] not in api_client.get_task_ids(task["column_id"])


@pytest.mark.negative
@allure.feature("API: задачи")
@allure.story("Создание задачи")
@allure.title("Задача без названия не создаётся: {case}")
@pytest.mark.parametrize(
    ("case", "extra"),
    [("empty_title", {"title": ""}), ("missing_title", {})],
    ids=["empty_title", "missing_title"],
)
def test_create_task_without_title(
    api_client: YougileApi,
    column_id: str,
    case: str,
    extra: dict[str, str],
) -> None:
    payload = {"columnId": column_id, **extra}

    with allure.step(f"POST /tasks ({case})"):
        response = api_client.create_task(payload)
    task_id = json_or_empty(response).get("id")

    try:
        with allure.step("Проверить статус 400"):
            assert response.status_code == 400, response.text

        with allure.step("Проверить, что id задачи не вернулся"):
            assert task_id is None, "Задача без названия создана"

        with allure.step("Проверить, что колонка осталась пустой"):
            assert api_client.get_task_ids(column_id) == []
    finally:
        if task_id:
            api_client.delete_task(str(task_id))


@pytest.mark.negative
@allure.feature("API: задачи")
@allure.story("Получение задачи")
@allure.title("Запрос несуществующей задачи возвращает 404")
def test_get_nonexistent_task(api_client: YougileApi) -> None:
    with allure.step("GET /tasks/{случайный UUID}"):
        response = api_client.get_task(str(uuid4()))

    with allure.step("Проверить статус 404"):
        assert response.status_code == 404, response.text
