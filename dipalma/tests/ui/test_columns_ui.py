"""UI-тесты колонок (тест-кейс 190)."""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi
from pages.main import ProjectsPage

pytestmark = pytest.mark.ui


@allure.feature("UI: колонки")
@allure.story("Переименование колонки")
@allure.title("Колонка переименовывается через меню (ТК-190)")
def test_rename_column(
    api_client: YougileApi,
    project: dict[str, str],
    board: dict[str, str],
    column: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    new_title = f"Renamed column {uuid4().hex[:8]}"

    with allure.step("Открыть доску тестового проекта"):
        projects_page.open_board(project["title"], board["title"])

    with allure.step("Выбрать «Переименовать» и ввести новое название"):
        projects_page.rename_column(column["title"], new_title)

    with allure.step("Проверить новое название на доске"):
        assert projects_page.is_text_visible(new_title), (
            "Новое название колонки не отображается"
        )

    with allure.step("Проверить новое название через API"):
        projects_page.wait_for(
            lambda: api_client.get_column(column["id"]).json().get("title")
            == new_title,
            "Название колонки не сохранилось",
        )
