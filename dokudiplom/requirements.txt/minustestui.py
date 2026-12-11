
import allure
import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from pages.main import ProjectsPage

pytestmark = [pytest.mark.ui, pytest.mark.negative]

@allure.feature("Проекты")
@allure.story("Создание проекта")
@allure.title("Проект с пустым названием не создаётся")
@pytest.mark.parametrize(
    "empty_value",
    ["", " ", "   "],
    ids=["empty", "space", "three_spaces"],
)
def test_create_project_with_empty_title_is_rejected(
    projects_page: ProjectsPage,
    empty_value: str,
) -> None:
    with allure.step(f"Открыть форму и отправить название {empty_value!r}"):
        projects_page.open_create_project_form()
        projects_page.submit_project_title(empty_value)

    with allure.step("Убедиться, что проект не создан"):
        assert not projects_page.is_project_creation_form_submitted(), (
            f"Форма закрылась — проект с названием {empty_value!r} был отправлен"
        )
        assert (
            projects_page.is_project_creation_form_visible()
            or projects_page.has_validation_error()
        ), "Нет ни открытой формы, ни сообщения валидации"

from uuid import uuid4

pytestmark = [pytest.mark.ui, pytest.mark.negative]

@allure.feature("Задачи")
@allure.story("Добавление задачи")
@allure.title("Задача с пустым названием не добавляется")
@pytest.mark.parametrize(
    "empty_value",
    ["", " ", "   "],
    ids=["empty", "space", "three_spaces"],
)
def test_add_task_with_empty_title_is_rejected(
    projects_page: ProjectsPage,
    empty_value: str,
) -> None:
    project_title = f"Project For Empty Task {uuid4().hex[:8]}"

    with allure.step("Создать проект и открыть его"):
        projects_page.create_project(project_title)
        projects_page.wait_until_project_visible(project_title)
        projects_page.open_project(project_title)

    try:
        with allure.step("Зафиксировать задачи до добавления"):
            before = projects_page.get_task_titles()

        with allure.step(f"Отправить задачу с названием {empty_value!r}"):
            projects_page.add_task(empty_value)

        with allure.step("Дождаться, что сервер не вернул новую задачу"):
            projects_page.wait_until_tasks_count(before_expected=len(before))

        with allure.step("Проверить, что задач не стало больше"):
            after = projects_page.get_task_titles()
            assert len(after) == len(before), (
                f"Количество задач изменилось: было {len(before)}, "
                f"стало {len(after)}"
            )
    finally:
        with allure.step("Удалить тестовый проект"):
            projects_page.open_projects_list()
            projects_page.delete_project(project_title)
