"""API-тесты проектов (запросы 02-04 коллекции Postman)."""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi, json_or_empty

pytestmark = pytest.mark.api


@allure.feature("API: проекты")
@allure.story("Создание проекта")
@allure.title("Проект создаётся с валидным названием")
def test_create_project(api_client: YougileApi) -> None:
    title = f"API project {uuid4().hex[:8]}"

    with allure.step("POST /projects"):
        response = api_client.create_project(title)
    project_id = json_or_empty(response).get("id")

    try:
        with allure.step("Проверить статус 201 и id проекта"):
            assert response.status_code == 201, response.text
            assert project_id, "В ответе нет id проекта"

        with allure.step("GET /projects/{id}: проект сохранён"):
            saved = api_client.get_project(str(project_id))
            assert saved.status_code == 200, saved.text
            assert saved.json()["title"] == title
    finally:
        if project_id:
            with allure.step("Удалить проект"):
                api_client.delete_project(str(project_id))


@allure.feature("API: проекты")
@allure.story("Получение проекта")
@allure.title("Проект возвращается по id")
def test_get_project_by_id(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    with allure.step("GET /projects/{id}"):
        response = api_client.get_project(project["id"])

    with allure.step("Проверить статус 200"):
        assert response.status_code == 200, response.text

    with allure.step("Проверить id и название проекта"):
        body = response.json()
        assert body["id"] == project["id"]
        assert body["title"] == project["title"]


@allure.feature("API: проекты")
@allure.story("Список проектов")
@allure.title("Созданный проект есть в списке проектов")
def test_get_projects_list(
    api_client: YougileApi,
    project: dict[str, str],
) -> None:
    with allure.step("GET /projects"):
        response = api_client.get_projects()

    with allure.step("Проверить статус 200 и массив в content"):
        assert response.status_code == 200, response.text
        content = response.json().get("content")
        assert isinstance(content, list), "Поле content не массив"

    with allure.step("Проверить, что тестовый проект есть в списке"):
        ids = [item["id"] for item in content]
        assert project["id"] in ids, "Проекта нет в списке"
