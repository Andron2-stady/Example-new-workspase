"""UI-тесты авторизации (тест-кейсы 183, 184)."""
import allure
import pytest

from config import UNKNOWN_EMAIL, WRONG_PASSWORD, Settings
from pages.auth import AuthPage

pytestmark = pytest.mark.ui


@allure.feature("UI: авторизация")
@allure.story("Вход в систему")
@allure.title("Пользователь входит по верным e-mail и паролю (ТК-183)")
def test_login_with_valid_credentials(
    auth_page: AuthPage,
    settings: Settings,
) -> None:
    with allure.step("Открыть страницу входа"):
        auth_page.open()
        assert auth_page.is_login_form_visible(), "Нет формы входа"

    with allure.step("Ввести e-mail"):
        auth_page.enter_email(settings.login)

    with allure.step("Ввести пароль"):
        auth_page.enter_password(settings.password)

    with allure.step("Нажать «Войти»"):
        auth_page.submit()

    with allure.step("Проверить, что открылось рабочее пространство"):
        assert auth_page.is_workspace_opened(), (
            "Рабочее пространство не открылось"
        )


@pytest.mark.negative
@allure.feature("UI: авторизация")
@allure.story("Вход в систему")
@allure.title("Вход с неверными данными не выполняется")
@pytest.mark.parametrize(
    "use_real_email",
    [True, False],
    ids=["wrong_password", "unknown_email"],
)
def test_login_with_invalid_credentials(
    auth_page: AuthPage,
    settings: Settings,
    use_real_email: bool,
) -> None:
    email = settings.login if use_real_email else UNKNOWN_EMAIL

    with allure.step("Открыть страницу входа"):
        auth_page.open()

    with allure.step("Ввести e-mail и неверный пароль, нажать «Войти»"):
        auth_page.login(email, WRONG_PASSWORD)

    with allure.step("Проверить, что вход не выполнен"):
        assert not auth_page.is_workspace_opened(timeout=5), (
            "Вход выполнен с неверными данными"
        )
        assert auth_page.is_login_form_visible(), "Форма входа пропала"


@allure.feature("UI: авторизация")
@allure.story("Восстановление пароля")
@allure.title("Форма «Забыли пароль?» принимает e-mail (ТК-184)")
def test_password_recovery_form(
    auth_page: AuthPage,
    settings: Settings,
) -> None:
    with allure.step("Открыть страницу входа"):
        auth_page.open()

    with allure.step("Нажать «Забыли пароль?»"):
        auth_page.open_password_recovery()

    with allure.step("Ввести действующий e-mail"):
        auth_page.enter_email(settings.login)

    with allure.step("Проверить, что кнопка подтверждения активна"):
        assert auth_page.is_recovery_submit_enabled(), (
            "Кнопка подтверждения неактивна"
        )
