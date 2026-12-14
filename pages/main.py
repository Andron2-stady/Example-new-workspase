"""Рабочее пространство YouGile после входа."""
import allure

from pages.base_page import BasePage
from pages.locators import MainLocators, by_text


class ProjectsPage(BasePage):
    """Список проектов и открытая доска."""

    @allure.step("Проверить, что на экране есть текст")
    def is_text_visible(self, text: str) -> bool:
        """True, если text виден на странице."""
        return self.is_visible(by_text(text))

    @allure.step("Открыть доску проекта")
    def open_board(self, project_title: str, board_title: str) -> None:
        """Открыть проект в списке, затем его доску.

        «Добавить задачу» есть только на открытой доске.
        Пока этой надписи нет, клики по названиям ещё не довели до доски.
        """
        self.click(by_text(project_title))
        self.click(by_text(board_title))
        self.find_visible(MainLocators.ADD_TASK)
