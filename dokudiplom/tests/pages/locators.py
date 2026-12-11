"""Локаторы элементов интерфейса YouGile.

Все локаторы собраны в одном файле. Перед первым запуском сверьте их
с реальной вёрсткой: DevTools (F12) -> вкладка Elements -> Ctrl+F ->
вставить XPath/CSS. Если элемент не находится, правьте только здесь.
"""
from selenium.webdriver.common.by import By

Locator = tuple[str, str]

RENAME_ITEM = "Переименовать"
DELETE_ITEM = "Удалить"


def by_text(text: str) -> Locator:
    """Элемент, собственный текст которого совпадает с text."""
    return By.XPATH, f"//*[normalize-space(text())='{text}']"


def button_with_text(*texts: str) -> Locator:
    """Кнопка (button или role=button) с одним из указанных текстов."""
    condition = " or ".join(f"normalize-space()='{text}'" for text in texts)
    return By.XPATH, f"//*[self::button or @role='button'][{condition}]"


def add_task_button(column_title: str) -> Locator:
    """Кнопка «Добавить задачу» внутри колонки с указанным названием."""
    return By.XPATH, (
        f"//*[normalize-space(text())='{column_title}']"
        "/ancestor::*[.//*[contains(normalize-space(text()),"
        " 'Добавить задачу')]][1]"
        "//*[contains(normalize-space(text()), 'Добавить задачу')]"
    )


class AuthLocators:
    """Страница входа."""

    EMAIL_INPUT: Locator = (
        By.CSS_SELECTOR,
        "input[type='email'], input[name='email'], input[name='login']",
    )
    PASSWORD_INPUT: Locator = (By.CSS_SELECTOR, "input[type='password']")
    LOGIN_BUTTON: Locator = button_with_text("Войти")
    FORGOT_PASSWORD_LINK: Locator = by_text("Забыли пароль?")
    RECOVERY_SUBMIT_BUTTON: Locator = button_with_text(
        "Подтвердить",
        "Отправить",
        "Восстановить",
    )


class MainLocators:
    """Рабочее пространство после входа."""

    PROJECTS_MENU: Locator = by_text("Проекты")
    WORKSPACE_MARKER: Locator = PROJECTS_MENU
    # Кнопка «три точки» рядом с элементом. Ищется относительно
    # элемента, если контекстное меню не открылось правым кликом.
    MORE_BUTTON_NEAR: Locator = (
        By.XPATH,
        "./ancestor::*[position() <= 3]//*[@title='Ещё' or "
        "@aria-label='Ещё' or contains(@class, 'more') or "
        "contains(@class, 'dots')]",
    )


class ProjectLocators:
    """Форма создания проекта."""

    ADD_PROJECT_BUTTON: Locator = (
        By.XPATH,
        "//*[@title='Создать проект' or @aria-label='Создать проект' "
        "or normalize-space(text())='Создать проект' "
        "or normalize-space(text())='Добавить проект']",
    )
    TITLE_INPUT: Locator = (
        By.XPATH,
        "//input[contains(@placeholder, 'азвание')]",
    )
    SAVE_BUTTON: Locator = button_with_text(
        "Сохранить",
        "Создать",
        "Добавить проект",
    )


class TaskLocators:
    """Карточка задачи (окно справа)."""

    DIALOG: Locator = (By.CSS_SELECTOR, "[role='dialog']")
    TITLE_FIELD: Locator = (
        By.CSS_SELECTOR,
        "[role='dialog'] textarea, [role='dialog'] [contenteditable='true']",
    )
    COMPLETE_CHECKBOX: Locator = (
        By.CSS_SELECTOR,
        "[role='dialog'] [role='checkbox'], "
        "[role='dialog'] input[type='checkbox']",
    )
    CONFIRM_DELETE_BUTTON: Locator = button_with_text("Удалить")
