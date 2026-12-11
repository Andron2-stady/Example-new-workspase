"""UI-тесты проектов (тест-кейсы 185, 186)."""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi
from pages.main import ProjectsPage

pytestmark = pytest.mark.ui


@allure.feature("UI: проекты")
@allure.story("Создание проекта")
@allure.title("Проект создаётся через форму «Создать проект» (ТК-185)")
def test_create_project(
    api_client: YougileApi,
    projects_page: ProjectsPage,
) -> None:
    title = f"UI project {uuid4().hex[:8]}"
    project_id: str | None = None

    try:
        with allure.step("Открыть раздел «Проекты»"):
            projects_page.open_projects_section()

        with allure.step(f"Создать проект «{title}»"):
            projects_page.create_project(title)

        with allure.step("Проверить, что проект отображается в списке"):
            assert projects_page.is_text_visible(title), (
                "Проект не появился в списке"
            )

        with allure.step("Проверить через API, что проект сохранён"):
            project_id = projects_page.wait_for(
                lambda: api_client.find_project_id(title),
                f"Проект «{title}» не найден через API",
            )
    finally:
        project_id = project_id or api_client.find_project_id(title)
        if project_id:
            with allure.step("Удалить тестовый проект"):
                api_client.update_project(project_id, {"deleted": True})


@allure.feature("UI: проекты")
@allure.story("Переименование проекта")
@allure.title("Проект переименовывается через меню (ТК-186)")
def test_rename_project(
    api_client: YougileApi,
    project: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    new_title = f"Renamed project {uuid4().hex[:8]}"

    with allure.step("Найти проект в списке"):
        projects_page.show_project(project["title"])

    with allure.step("Выбрать «Переименовать» и ввести новое название"):
        projects_page.rename_project(project["title"], new_title)

    with allure.step("Проверить новое название в интерфейсе"):
        assert projects_page.is_text_visible(new_title), (
            "Новое название не отображается"
        )

    with allure.step("Проверить новое название через API"):
        projects_page.wait_for(
            lambda: api_client.get_project(project["id"]).json().get("title")
            == new_title,
            "Название проекта не сохранилось",
        )
