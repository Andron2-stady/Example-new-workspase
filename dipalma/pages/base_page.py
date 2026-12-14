"""Базовый Page Object. Только явные ожидания, без time.sleep()."""
import sys
from collections.abc import Callable
from typing import Literal, TypeVar

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from pages.locators import CommonLocators, Locator, by_text

T = TypeVar("T")

SELECT_ALL_KEY = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
IGNORED_EXCEPTIONS = (
    StaleElementReferenceException,
    ElementClickInterceptedException,
    ElementNotInteractableException,
)
MENU_TIMEOUT = 3


class BasePage:
    """Общие действия со страницей."""

    def __init__(self, driver: WebDriver, timeout: float) -> None:
        self.driver = driver
        self.timeout = timeout

    def _wait(
        self,
        timeout: float | None = None,
        poll: float = 0.5,
    ) -> WebDriverWait:
        return WebDriverWait(
            self.driver,
            timeout or self.timeout,
            poll_frequency=poll,
            ignored_exceptions=IGNORED_EXCEPTIONS,
        )

    def _first_visible(self, locator: Locator) -> WebElement | None:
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

    def find_all_visible(self, locator: Locator) -> list[WebElement]:
        """Дождаться хотя бы одного элемента и вернуть все видимые."""
        self.find_visible(locator)
        return [
            element
            for element in self.driver.find_elements(*locator)
            if element.is_displayed()
        ]

    def scroll_to(self, element: WebElement) -> None:
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def click(self, locator: Locator) -> None:
        """Дождаться видимого активного элемента и кликнуть по нему."""

        def try_click(_: WebDriver) -> bool:
            element = self._first_visible(locator)
            if element is None or not element.is_enabled():
                return False
            self.scroll_to(element)
            element.click()
            return True

        self._wait().until(try_click, message=f"Не удалось кликнуть {locator}")

    def type_text(self, locator: Locator, text: str) -> None:
        element = self.find_visible(locator)
        element.clear()
        element.send_keys(text)

    def is_visible(
            self, locator: Locator, timeout: float | None = None) -> bool:
        try:
            self.find_visible(locator, timeout)
        except TimeoutException:
            return False
        return True

    def wait_absent(
        self,
        locator: Locator,
        timeout: float | None = None,
    ) -> bool:
        """Дождаться, что видимых элементов по локатору не осталось."""
        try:
            self._wait(timeout).until(
                lambda _: self._first_visible(locator) is None,
            )
        except TimeoutException:
            return False
        return True

    def press(self, key: str) -> None:
        ActionChains(self.driver).send_keys(key).perform()

    def replace_focused_text(self, text: str) -> None:
        """Заменить текст в поле с фокусом и подтвердить Enter."""
        active = self.driver.switch_to.active_element
        active.send_keys(SELECT_ALL_KEY, "a")
        active.send_keys(text)
        active.send_keys(Keys.ENTER)

    def find_editable_with_value(
        self,
        value: str,
        timeout: float | None = None,
    ) -> WebElement:
        """Найти видимое поле ввода, в котором записан value."""

        def search(_: WebDriver) -> WebElement | Literal[False]:
            fields = self.driver.find_elements(
                *CommonLocators.EDITABLE_FIELDS,
            )
            for field in fields:
                if not field.is_displayed():
                    continue
                current = field.get_attribute("value") or field.text
                if current.strip() == value:
                    return field
            return False

        return self._wait(timeout).until(
            search,
            message=f"Не найдено поле со значением «{value}»",
        )

    def wait_for(
        self,
        condition: Callable[[], T | None],
        message: str,
        timeout: float | None = None,
    ) -> T:
        """Опрашивать условие (например, ответ API), пока оно не вернёт
        истинное значение, и вернуть его.

        Интервал 2 с — чтобы не упираться в лимит запросов API.
        Внутренняя функция возвращает T или False: для WebDriverWait
        False означает «ждать дальше», поэтому until() возвращает T.
        """

        def check(_: WebDriver) -> T | Literal[False]:
            try:
                result = condition()
            except ValueError:
                # Ответ API не JSON — пробуем ещё раз
                return False
            if result:
                return result
            return False

        return self._wait(timeout, poll=2).until(check, message=message)

    def choose_in_context_menu(self, target: Locator, item: str) -> None:
        """Открыть меню элемента (правый клик или «три точки»)
        и выбрать пункт."""
        element = self.find_visible(target)
        self.scroll_to(element)
        ActionChains(self.driver).move_to_element(element).context_click(
            element,
        ).perform()
        item_locator = by_text(item)
        if not self.is_visible(item_locator, timeout=MENU_TIMEOUT):
            self.press(Keys.ESCAPE)
            ActionChains(self.driver).move_to_element(element).perform()
            buttons = element.find_elements(*CommonLocators.MORE_BUTTON_NEAR)
            visible = [button for button in buttons if button.is_displayed()]
            if visible:
                visible[0].click()
        self.click(item_locator)

    def drag_and_drop(self, source: Locator, target: Locator) -> None:
        """Перетащить элемент мышью.

        Сначала небольшой сдвиг: библиотеки drag-and-drop начинают
        перетаскивание только после движения курсора.
        """
        source_element = self.find_visible(source)
        target_element = self.find_visible(target)
        self.scroll_to(source_element)
        actions = ActionChains(self.driver)
        actions.click_and_hold(source_element)
        actions.move_by_offset(10, 10)
        actions.move_to_element(target_element)
        actions.move_by_offset(0, 5)
        actions.release()
        actions.perform()
