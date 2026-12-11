"""API-тесты задач YouGile."""
from uuid import uuid4

import allure
import pytest

from yougile_api import YougileApi

pytestmark = pytest.mark.api


@allure.feature("API: задачи")
@allure.story("Создание задачи")
@allure.title("Задача создаётся с одним обязательным полем title")
def test_create_task_with_title_only(api_client: YougileApi) -> None:
    title = f"Autotest task {uuid4().hex[:8]}"

    with allure.step("Создать задачу, передав только title"):
        response = api_client.create_task({"title": title})
    task_id = response.json().get("id")

    try:
        with allure.step("Проверить статус 201 и id задачи"):
            assert response.status_code == 201, response.text
            assert task_id, "В ответе нет id задачи"
    finally:
        if task_id:
            with allure.step("Удалить задачу"):
                api_client.update_task(task_id, {"deleted": True})


@allure.feature("API: задачи")
@allure.story("Перемещение задачи")
@allure.title("Задача перемещается в другую колонку")
def test_move_task_to_another_column(
    api_client: YougileApi,
    board_id: str,
    task: dict[str, str],
) -> None:
    with allure.step("Создать вторую колонку на той же доске"):
        column_title = f"Autotest column {uuid4().hex[:8]}"
        response = api_client.create_column(column_title, board_id)
        assert response.status_code == 201, response.text
        target_column_id = response.json()["id"]

    with allure.step("Переместить задачу во вторую колонку"):
        response = api_client.update_task(
            task["id"],
            {"columnId": target_column_id},
        )
        assert response.status_code == 200, response.text

    with allure.step("Проверить, что у задачи новая колонка"):
        saved_task = api_client.get_task(task["id"]).json()
        assert saved_task["columnId"] == target_column_id


@allure.feature("API: задачи")
@allure.story("Список задач")
@allure.title("Список задач колонки содержит созданную задачу")
def test_get_task_list_by_column(
    api_client: YougileApi,
    task: dict[str, str],
) -> None:
    with allure.step("Запросить список задач колонки"):
        response = api_client.get_task_list(task["column_id"])

    with allure.step("Проверить статус 200 и наличие задачи в списке"):
        assert response.status_code == 200, response.text
        content = response.json().get("content")
        assert isinstance(content, list), "Поле content не является массивом"
        assert task["id"] in [item["id"] for item in content]


@allure.feature("API: задачи")
@allure.story("Изменение задачи")
@allure.title("Название задачи изменяется")
def test_update_task_title(
    api_client: YougileApi,
    task: dict[str, str],
) -> None:
    new_title = f"Updated task {uuid4().hex[:8]}"

    with allure.step("Изменить название задачи"):
        response = api_client.update_task(task["id"], {"title": new_title})
        assert response.status_code == 200, response.text

    with allure.step("Проверить, что название сохранилось"):
        saved_task = api_client.get_task(task["id"]).json()
        assert saved_task["title"] == new_title


@pytest.mark.negative
@allure.feature("API: задачи")
@allure.story("Создание задачи")
@allure.title("Задача без названия не создаётся")
@pytest.mark.parametrize(
    "payload",
    [{"title": ""}, {}],
    ids=["empty_title", "no_title"],
)
def test_create_task_without_title_is_rejected(
    api_client: YougileApi,
    payload: dict[str, str],
) -> None:
    with allure.step(f"Отправить запрос на создание задачи: {payload!r}"):
        response = api_client.create_task(payload)
    task_id = response.json().get("id")

    try:
        with allure.step("Проверить статус 400 и отсутствие id задачи"):
            assert response.status_code == 400, response.text
            assert task_id is None, "Задача без названия была создана"
    finally:
        if task_id:
            with allure.step("Удалить ошибочно созданную задачу"):
                api_client.update_task(task_id, {"deleted": True})


@pytest.mark.negative
@allure.feature("API: задачи")
@allure.story("Получение задачи")
@allure.title("Запрос задачи с несуществующим id возвращает 404")
def test_get_task_by_nonexistent_id(api_client: YougileApi) -> None:
    with allure.step("Запросить задачу по случайному id"):
        response = api_client.get_task(str(uuid4()))

    with allure.step("Проверить статус 404"):
        assert response.status_code == 404, response.text
