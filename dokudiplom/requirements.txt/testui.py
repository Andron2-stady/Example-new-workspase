import allure
import pytest
from pages.main import ProjectsPage

@pytest.mark.ui
@allure.feature("Проекты")
@allure.story("Создание проекта")
@allure.title("Успешное создание проекта")
def test_create_project_positive(driver) -> None:
    projects_page = ProjectsPage(driver)
    title = "UI Project"

    with allure.step(f"Создать проект с названием '{title}'"):
        projects_page.create_project(title)

    with allure.step("Проверить, что открылась страница созданного проекта"):
        current_name = projects_page.get_current_project_name()
        assert title in current_name
@pytest.mark.ui
@allure.feature("Задачи")
@allure.story("Добавление задачи")
@allure.title("Успешное добавление задачи в проект")
def test_add_task_to_project_positive(
    driver
) -> None:
    projects_page = ProjectsPage(driver)
    project_title = "UI Project For Task"
    task_title = "UI Task"

    with allure.step(f"Создать проект '{project_title}'"):
        projects_page.create_project(project_title)

    with allure.step(f"Добавить задачу '{task_title}'"):
        projects_page.add_task(task_title)

    with allure.step("Проверить, что задача появилась на доске"):
        tasks = projects_page.get_task_titles()
        assert task_title in tasks
