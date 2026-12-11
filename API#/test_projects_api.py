"""API-тесты проектов YouGile."""
from uuid import uuid4

import allure
import pytest

from yougile_api import YougileApi

pytestmark = pytest.mark.api


@allure.feature("API: проекты")
@allure.story("Создание проекта")
@allure.title("Проект создаётся с валидным названием")
def test_create_project(api_client: YougileApi) -> None:
    title = f"Autotest project {uuid4().hex[:8]}"

    with allure.step("Создать проект"):
        response = api_client.create_project(title)
    project_id = response.json().get("id")

    try:
        with allure.step("Проверить статус 201 и id проекта"):
            assert response.status_code == 201, response.text
            assert project_id, "В ответе нет id проекта"
    finally:
        if project_id:
            with allure.step("Удалить проект"):
                api_client.update_project(project_id, {"deleted": True})


@allure.feature("API: проекты")
@allure.story("Получение проекта")
@allure.title("Проект возвращается по id")
def test_get_project_by_id(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    with allure.step("Запросить проект по id"):
        response = api_client.get_project(project["id"])

    with allure.step("Проверить статус 200 и данные проекта"):
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["id"] == project["id"]
        assert body["title"] == project["title"]


@allure.feature("API: проекты")
@allure.story("Список проектов")
@allure.title("Список проектов возвращается массивом в поле content")
def test_get_projects_list(api_client: YougileApi) -> None:
    with allure.step("Запросить список проектов"):
        response = api_client.get_projects()

    with allure.step("Проверить статус 200 и массив в content"):
        assert response.status_code == 200, response.text
        assert isinstance(response.json().get("content"), list)
