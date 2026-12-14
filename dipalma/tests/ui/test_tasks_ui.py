"""UI-тесты задач (тест-кейсы 187, 188, 189, 191)."""
from uuid import uuid4

import allure
import pytest

from api.yougile_api import YougileApi
from pages.main import ProjectsPage

pytestmark = pytest.mark.ui


@allure.feature("UI: задачи")
@allure.story("Создание задачи")
@allure.title("Задача добавляется в колонку (ТК-187)")
def test_create_task(
    api_client: YougileApi,
    project: dict[str, str],
    board: dict[str, str],
    column: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    task_title = f"UI task {uuid4().hex[:8]}"

    with allure.step("Открыть доску тестового проекта"):
        projects_page.open_board(project["title"], board["title"])

    with allure.step(f"Добавить задачу «{task_title}»"):
        projects_page.add_task(column["title"], task_title)

    with allure.step("Проверить, что задача отображается на доске"):
        assert projects_page.is_text_visible(task_title), (
            "Задача не появилась на доске"
        )

    with allure.step("Проверить через API, что задача сохранена"):
        projects_page.wait_for(
            lambda: task_title in api_client.get_task_titles(column["id"]),
            "Задача не найдена в колонке через API",
        )


@allure.feature("UI: задачи")
@allure.story("Редактирование задачи")
@allure.title(
    "Название задачи меняется, задача отмечается выполненной (ТК-188)",
)
def test_edit_and_complete_task(
    api_client: YougileApi,
    project: dict[str, str],
    board: dict[str, str],
    task: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    new_title = f"Edited task {uuid4().hex[:8]}"

    with allure.step("Открыть доску и задачу"):
        projects_page.open_board(project["title"], board["title"])
        projects_page.open_task(task["title"])

    with allure.step(f"Изменить название на «{new_title}»"):
        projects_page.rename_opened_task(task["title"], new_title)

    with allure.step("Отметить задачу выполненной"):
        projects_page.complete_opened_task()

    with allure.step("Закрыть карточку задачи"):
        projects_page.close_task()

    with allure.step("Проверить через API новое название"):
        projects_page.wait_for(
            lambda: api_client.get_task(task["id"]).json().get("title")
            == new_title,
            "Название задачи не сохранилось",
        )

    with allure.step("Проверить через API статус «выполнена»"):
        projects_page.wait_for(
            lambda: api_client.get_task(task["id"]).json().get("completed")
            is True,
            "Задача не отмечена выполненной",
        )


@allure.feature("UI: задачи")
@allure.story("Удаление задачи")
@allure.title("Задача удаляется через меню (ТК-189)")
def test_delete_task(
    api_client: YougileApi,
    project: dict[str, str],
    board: dict[str, str],
    task: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    with allure.step("Открыть доску тестового проекта"):
        projects_page.open_board(project["title"], board["title"])

    with allure.step("Выбрать «Удалить» в меню задачи и подтвердить"):
        projects_page.delete_task(task["title"])

    with allure.step("Проверить, что задачи нет на доске"):
        assert projects_page.is_text_absent(task["title"]), (
            "Задача осталась на доске"
        )

    with allure.step("Проверить через API, что задача удалена"):
        projects_page.wait_for(
            lambda: api_client.is_task_deleted(task["id"]),
            "Задача не удалена по данным API",
        )


@allure.feature("UI: задачи")
@allure.story("Перемещение задачи")
@allure.title("Задача перетаскивается мышью в другую колонку (ТК-191)")
def test_move_task_drag_and_drop(
    api_client: YougileApi,
    project: dict[str, str],
    board: dict[str, str],
    task: dict[str, str],
    second_column: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    with allure.step("Открыть доску тестового проекта"):
        projects_page.open_board(project["title"], board["title"])

    with allure.step("Перетащить задачу из колонки A в колонку B"):
        projects_page.move_task(task["title"], second_column["title"])

    with allure.step("Проверить через API, что задача в колонке B"):
        projects_page.wait_for(
            lambda: api_client.get_task(task["id"]).json().get("columnId")
            == second_column["id"],
            "Задача не переместилась в колонку B",
        )
