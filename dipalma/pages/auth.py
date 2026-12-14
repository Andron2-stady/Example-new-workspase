"""Страница входа в YouGile."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from pages.locators import AuthLocators


class AuthPage(BasePage):
    """Вход в систему и восстановление пароля."""

    def __init__(self, driver: WebDriver, url: str, timeout: float) -> None:
        super().__init__(driver, timeout)
        self.url = url

    def open(self) -> None:
        self.driver.get(self.url)
        self.find_visible(AuthLocators.EMAIL_INPUT)

    def is_login_form_visible(self) -> bool:
        return self.is_visible(AuthLocators.EMAIL_INPUT) and self.is_visible(
            AuthLocators.PASSWORD_INPUT,
        )

    def enter_email(self, email: str) -> None:
        self.type_text(AuthLocators.EMAIL_INPUT, email)

    def enter_password(self, password: str) -> None:
        self.type_text(AuthLocators.PASSWORD_INPUT, password)

    def submit(self) -> None:
        self.click(AuthLocators.SUBMIT_BUTTON)

    def login(self, email: str, password: str) -> None:
        self.enter_email(email)
        self.enter_password(password)
        self.submit()

    def is_workspace_opened(self, timeout: float | None = None) -> bool:
        """Вход выполнен: ушли со страницы логина, поля пароля нет."""

        def opened(driver: WebDriver) -> bool:
            if "login" in driver.current_url.lower():
                return False
            return self._first_visible(AuthLocators.PASSWORD_INPUT) is None

        try:
            self._wait(timeout).until(opened)
        except TimeoutException:
            return False
        return True

    def open_password_recovery(self) -> None:
        self.click(AuthLocators.FORGOT_PASSWORD)

    def is_recovery_submit_enabled(self) -> bool:
        """Кнопка подтверждения восстановления стала активной."""

        def enabled(_: WebDriver) -> bool:
            button = self._first_visible(AuthLocators.RECOVERY_SUBMIT)
            if button is None:
                return False
            disabled = button.get_attribute("aria-disabled") == "true"
            return button.is_enabled() and not disabled

        try:
            self._wait().until(enabled)
        except TimeoutException:
            return False
        return True
