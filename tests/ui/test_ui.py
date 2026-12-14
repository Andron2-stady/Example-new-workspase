"""Пять UI-тестов YouGile: форма входа, вход, проект и задача.

Тест описывает, что видно на экране.
Клики и ожидания спрятаны в Page Object.
Данные для проекта и задачи готовит API в фикстурах, не другой UI-тест.
"""
import allure
import pytest

from config import WRONG_PASSWORD, Settings
from pages.auth import AuthPage
from pages.main import ProjectsPage

pytestmark = pytest.mark.ui


@allure.feature("UI")
@allure.title("На странице входа видны поля почты и пароля")
def test_login_page_when_opened_then_form_is_visible(
    auth_page: AuthPage,
) -> None:
    """Форма входа отрисовалась и готова к заполнению."""
    auth_page.open()

    assert auth_page.is_login_form_visible(), "Форма входа не отображается"


@allure.feature("UI")
@allure.title("Верные данные открывают рабочее пространство")
def test_login_when_credentials_valid_then_workspace_opens(
    auth_page: AuthPage,
    settings: Settings,
) -> None:
    """После «Войти» поле пароля исчезает: пользователь внутри системы."""
    auth_page.open()

    auth_page.login(settings.login, settings.password)

    assert auth_page.is_workspace_opened(), (
        "Рабочее пространство не открылось"
    )


@allure.feature("UI")
@pytest.mark.negative
@allure.title("Неверный пароль оставляет пользователя на странице входа")
def test_login_when_password_wrong_then_stay_on_login_page(
    auth_page: AuthPage,
    settings: Settings,
) -> None:
    """Чужой пароль не пускает внутрь, форма входа остаётся на экране."""
    auth_page.open()

    auth_page.login(settings.login, WRONG_PASSWORD)

    assert not auth_page.is_workspace_opened(timeout=5), (
        "Вход выполнен с неверным паролем"
    )
    assert auth_page.is_login_form_visible(), "Форма входа пропала"


@allure.feature("UI")
@allure.title("Проект, созданный через API, виден в списке")
def test_project_when_created_via_api_then_visible_in_list(
    project: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    """Название проекта из фикстуры есть на экране после входа."""
    visible = projects_page.is_text_visible(project["title"])

    assert visible, f"Проект «{project['title']}» не виден в списке"


@allure.feature("UI")
@allure.title("Задача, созданная через API, видна на доске")
def test_task_when_created_via_api_then_visible_on_board(
    project: dict[str, str],
    board: dict[str, str],
    task: dict[str, str],
    projects_page: ProjectsPage,
) -> None:
    """Открытая доска показывает задачу, созданную через API."""
    projects_page.open_board(project["title"], board["title"])

    assert projects_page.is_text_visible(task["title"]), (
        f"Задача «{task['title']}» не видна на доске"
    )
