"""Page Object рабочего пространства: проекты, доски, колонки, задачи."""
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage
from pages.locators import (
    DELETE_ITEM,
    RENAME_ITEM,
    MainLocators,
    ProjectLocators,
    TaskLocators,
    add_task_button,
    by_text,
)


class ProjectsPage(BasePage):
    """Действия с проектами, досками, колонками и задачами."""

    # --- Общее ---

    def is_text_visible(self, text: str, timeout: float | None = None) -> bool:
        return self.is_visible(by_text(text), timeout)

    def is_text_absent(self, text: str) -> bool:
        return self.wait_absent(by_text(text))

    # --- Проекты ---

    def open_projects_section(self) -> None:
        self.click(MainLocators.PROJECTS_MENU)

    def show_project(self, title: str) -> None:
        """Сделать проект видимым в левом меню."""
        if not self.is_text_visible(title, timeout=3):
            self.open_projects_section()
        self.find_visible(by_text(title))

    def create_project(self, title: str) -> None:
        self.click(ProjectLocators.ADD_PROJECT_BUTTON)
        self.type_text(ProjectLocators.TITLE_INPUT, title)
        self.click(ProjectLocators.SAVE_BUTTON)

    def rename_project(self, old_title: str, new_title: str) -> None:
        self.show_project(old_title)
        self.choose_in_context_menu(by_text(old_title), RENAME_ITEM)
        self.replace_focused_text(new_title)

    def open_board(self, project_title: str, board_title: str) -> None:
        self.show_project(project_title)
        if not self.is_text_visible(board_title, timeout=3):
            self.click(by_text(project_title))
        self.click(by_text(board_title))

    # --- Колонки ---

    def rename_column(self, old_title: str, new_title: str) -> None:
        self.choose_in_context_menu(by_text(old_title), RENAME_ITEM)
        self.replace_focused_text(new_title)

    # --- Задачи ---

    def add_task(self, column_title: str, task_title: str) -> None:
        self.click(add_task_button(column_title))
        self.replace_focused_text(task_title)
        self.press(Keys.ESCAPE)

    def open_task(self, title: str) -> None:
        self.click(by_text(title))
        self.find_visible(TaskLocators.DIALOG)

    def rename_opened_task(self, new_title: str) -> None:
        self.click(TaskLocators.TITLE_FIELD)
        self.replace_focused_text(new_title)

    def complete_opened_task(self) -> None:
        self.click(TaskLocators.COMPLETE_CHECKBOX)

    def close_task(self) -> None:
        self.press(Keys.ESCAPE)
        self.wait_absent(TaskLocators.DIALOG)

    def delete_task(self, title: str) -> None:
        self.choose_in_context_menu(by_text(title), DELETE_ITEM)
        self.click(TaskLocators.CONFIRM_DELETE_BUTTON)

    def move_task(self, task_title: str, target_column_title: str) -> None:
        """Перетащить задачу мышью в другую колонку."""
        source = self.find_visible(by_text(task_title))
        target = self.find_visible(add_task_button(target_column_title))
        (
            ActionChains(self.driver)
            .click_and_hold(source)
            .move_by_offset(10, 10)
            .move_to_element(target)
            .release()
            .perform()
        )
