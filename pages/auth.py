"""Страница входа в YouGile."""
import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from pages.locators import AuthLocators


class AuthPage(BasePage):
    """Вход в систему."""

    def __init__(self, driver: WebDriver, url: str, timeout: float) -> None:
        """Запомнить адрес страницы входа."""
        super().__init__(driver, timeout)
        self.url = url

    @allure.step("Открыть страницу входа")
    def open(self) -> None:
        """Открыть страницу и дождаться поля e-mail."""
        self.driver.get(self.url)
        self.find_visible(AuthLocators.EMAIL_INPUT)

    @allure.step("Проверить, что форма входа видна")
    def is_login_form_visible(self) -> bool:
        """True, если на экране есть поля e-mail и пароля."""
        return self.is_visible(AuthLocators.EMAIL_INPUT) and self.is_visible(
            AuthLocators.PASSWORD_INPUT,
        )

    @allure.step("Войти в YouGile")
    def login(self, email: str, password: str) -> None:
        """Ввести e-mail, пароль и нажать «Войти»."""
        self.type_text(AuthLocators.EMAIL_INPUT, email)
        self.type_text(AuthLocators.PASSWORD_INPUT, password)
        self.click(AuthLocators.SUBMIT_BUTTON)

    @allure.step("Проверить, что рабочее пространство открыто")
    def is_workspace_opened(self, timeout: float | None = None) -> bool:
        """True, если вход выполнен.

        Адрес после входа остаётся /team/ и сам по себе ни о чём не говорит.
        Надёжный признак: поля пароля на экране больше нет.
        """

        def opened(driver: WebDriver) -> bool:
            if "login" in driver.current_url.lower():
                return False
            return self._first_visible(AuthLocators.PASSWORD_INPUT) is None

        try:
            self._wait(timeout).until(opened)
        except TimeoutException:
            return False
        return True
