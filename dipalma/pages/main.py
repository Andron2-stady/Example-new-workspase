"""Рабочее пространство YouGile: проекты, доски, колонки, задачи."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage
from pages.locators import (
    DELETE_TEXT,
    RENAME_TEXT,
    MainLocators,
    add_task_button,
    by_text,
    column_by_title,
)

SHORT_TIMEOUT = 3


class ProjectsPage(BasePage):
    """Действия с проектами, досками, колонками и задачами."""

    # --- Общие проверки ---

    def is_text_visible(self, text: str) -> bool:
        return self.is_visible(by_text(text))

    def is_text_absent(self, text: str) -> bool:
        return self.wait_absent(by_text(text))

    # --- Проекты ---

    def open_projects_section(self) -> None:
        """Раскрыть раздел «Проекты», если кнопки создания не видно."""
        if not self.is_visible(MainLocators.ADD_PROJECT, SHORT_TIMEOUT):
            self.click(MainLocators.PROJECTS_SECTION)

    def create_project(self, title: str) -> None:
        self.click(MainLocators.ADD_PROJECT)
        if self.is_visible(MainLocators.TITLE_INPUT, SHORT_TIMEOUT):
            self.type_text(MainLocators.TITLE_INPUT, title)
        else:
            self.driver.switch_to.active_element.send_keys(title)
        if self.is_visible(MainLocators.SAVE_BUTTON, SHORT_TIMEOUT):
            self.click(MainLocators.SAVE_BUTTON)
        else:
            self.press(Keys.ENTER)

    def show_project(self, title: str) -> None:
        """Дождаться проекта в списке и прокрутить к нему."""
        self.scroll_to(self.find_visible(by_text(title)))

    def rename_project(self, old_title: str, new_title: str) -> None:
        self.choose_in_context_menu(by_text(old_title), RENAME_TEXT)
        self.replace_focused_text(new_title)

    # --- Доски и колонки ---

    def open_board(self, project_title: str, board_title: str) -> None:
        self.show_project(project_title)
        self.click(by_text(project_title))
        self.click(by_text(board_title))
        self.find_visible(MainLocators.ADD_TASK)

    def rename_column(self, old_title: str, new_title: str) -> None:
        self.choose_in_context_menu(by_text(old_title), RENAME_TEXT)
        self.replace_focused_text(new_title)

    # --- Задачи ---

    def add_task(self, column_title: str, task_title: str) -> None:
        self.click(add_task_button(column_title))
        field = self.driver.switch_to.active_element
        field.send_keys(task_title)
        field.send_keys(Keys.ENTER)
        self.press(Keys.ESCAPE)

    def open_task(self, title: str) -> None:
        self.click(by_text(title))

    def rename_opened_task(self, old_title: str, new_title: str) -> None:
        """Изменить название в открытой карточке задачи."""
        try:
            field = self.find_editable_with_value(
                old_title,
                SHORT_TIMEOUT * 2,
            )
            field.click()
        except TimeoutException:
            # Название в карточке — обычный текст: кликаем по копии
            # в открытой карточке (она последняя в документе).
            self.find_all_visible(by_text(old_title))[-1].click()
        self.replace_focused_text(new_title)

    def complete_opened_task(self) -> None:
        self.click(MainLocators.COMPLETE_TASK)

    def close_task(self) -> None:
        self.press(Keys.ESCAPE)

    def delete_task(self, title: str) -> None:
        self.choose_in_context_menu(by_text(title), DELETE_TEXT)
        if self.is_visible(MainLocators.CONFIRM_BUTTON, SHORT_TIMEOUT):
            self.click(MainLocators.CONFIRM_BUTTON)

    def move_task(self, task_title: str, column_title: str) -> None:
        self.drag_and_drop(by_text(task_title), column_by_title(column_title))
