"""Page Object страницы входа YouGile."""
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from pages.locators import AuthLocators, MainLocators


class AuthPage(BasePage):
    """Страница входа и восстановления пароля."""

    def __init__(self, driver: WebDriver, url: str, timeout: float) -> None:
        super().__init__(driver, timeout)
        self.url = url

    def open(self) -> None:
        self.driver.get(self.url)

    def is_login_form_visible(self) -> bool:
        return self.is_visible(AuthLocators.EMAIL_INPUT)

    def enter_email(self, email: str) -> None:
        self.type_text(AuthLocators.EMAIL_INPUT, email)

    def enter_password(self, password: str) -> None:
        self.type_text(AuthLocators.PASSWORD_INPUT, password)

    def submit(self) -> None:
        self.click(AuthLocators.LOGIN_BUTTON)

    def login(self, email: str, password: str) -> None:
        self.enter_email(email)
        self.enter_password(password)
        self.submit()

    def is_workspace_opened(self, timeout: float | None = None) -> bool:
        return self.is_visible(MainLocators.WORKSPACE_MARKER, timeout)

    def open_password_recovery(self) -> None:
        self.click(AuthLocators.FORGOT_PASSWORD_LINK)

    def is_recovery_submit_enabled(self) -> bool:
        button = self.find_visible(AuthLocators.RECOVERY_SUBMIT_BUTTON)
        return (
            button.is_enabled()
            and button.get_attribute("aria-disabled") != "true"
        )
