"""Базовый Page Object.

Здесь только общие действия с браузером.
Конкретные экраны YouGile описаны в страницах-наследниках.
Ожидания явные: WebDriverWait. time.sleep() не используется.
"""
import sys
from typing import Literal

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from pages.locators import Locator

SELECT_ALL_KEY = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
# Эти ошибки значит «элемент ещё не готов», а не «тест упал».
# WebDriverWait ловит их и пробует ещё раз до конца таймаута.
IGNORED_EXCEPTIONS = (
    StaleElementReferenceException,
    ElementClickInterceptedException,
    ElementNotInteractableException,
)


class BasePage:
    """Общие действия со страницей."""

    def __init__(self, driver: WebDriver, timeout: float) -> None:
        """Запомнить браузер и сколько секунд ждать элементы."""
        self.driver = driver
        self.timeout = timeout

    def _wait(self, timeout: float | None = None) -> WebDriverWait:
        """Построить ожидание. timeout=None берёт таймаут страницы."""
        return WebDriverWait(
            self.driver,
            timeout if timeout is not None else self.timeout,
            poll_frequency=0.5,
            ignored_exceptions=IGNORED_EXCEPTIONS,
        )

    def _first_visible(self, locator: Locator) -> WebElement | None:
        """Первый видимый элемент или None, если таких нет прямо сейчас."""
        for element in self.driver.find_elements(*locator):
            if element.is_displayed():
                return element
        return None

    def find_visible(
        self,
        locator: Locator,
        timeout: float | None = None,
    ) -> WebElement:
        """Дождаться первого видимого элемента по локатору."""

        def search(_: WebDriver) -> WebElement | Literal[False]:
            return self._first_visible(locator) or False

        return self._wait(timeout).until(
            search,
            message=f"Не найден видимый элемент {locator}",
        )

    def click(self, locator: Locator) -> None:
        """Дождаться видимого элемента и кликнуть по нему."""

        def try_click(_: WebDriver) -> bool:
            element = self._first_visible(locator)
            if element is None or not element.is_enabled():
                return False
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                element,
            )
            element.click()
            return True

        self._wait().until(
            try_click,
            message=f"Не удалось кликнуть {locator}",
        )

    def type_text(self, locator: Locator, text: str) -> None:
        """Очистить поле и ввести text."""
        element = self.find_visible(locator)
        element.click()
        element.send_keys(SELECT_ALL_KEY, "a")
        element.send_keys(text)

    def is_visible(
        self,
        locator: Locator,
        timeout: float | None = None,
    ) -> bool:
        """True, если элемент появился в пределах timeout."""
        try:
            self.find_visible(locator, timeout)
        except TimeoutException:
            return False
        return True
