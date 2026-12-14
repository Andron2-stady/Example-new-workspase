"""Локаторы UI YouGile.

Все локаторы собраны в одном файле: при изменении вёрстки правки
вносятся только здесь. Локаторы построены по видимому тексту и типам
полей. Проверить локатор: F12 -> Console -> $x("XPATH") или
document.querySelectorAll("CSS").
"""
from selenium.webdriver.common.by import By

Locator = tuple[str, str]

# Подписи интерфейса. Если в вашей версии YouGile текст другой,
# поменяйте его здесь.
ADD_TASK_TEXT = "Добавить задачу"
RENAME_TEXT = "Переименовать"
DELETE_TEXT = "Удалить"


def xpath_literal(text: str) -> str:
    """Строка для XPath с учётом кавычек внутри текста."""
    if "'" not in text:
        return f"'{text}'"
    if '"' not in text:
        return f'"{text}"'
    parts = text.split("'")
    return "concat('" + "', \"'\", '".join(parts) + "')"


def by_text(text: str) -> Locator:
    """Элемент, собственный текст которого совпадает с text."""
    literal = xpath_literal(text)
    return By.XPATH, f"//*[normalize-space(text())={literal}]"


def by_any_text(*texts: str) -> Locator:
    """Элемент, текст которого содержит один из вариантов подписи."""
    condition = " or ".join(
        f"contains(normalize-space(text()), {xpath_literal(text)})"
        for text in texts
    )
    return By.XPATH, f"//*[{condition}]"


def _column_xpath(title: str) -> str:
    """Колонка: ближайший предок заголовка с кнопкой добавления задачи."""
    literal = xpath_literal(title)
    add = xpath_literal(ADD_TASK_TEXT)
    return (
        f"//*[normalize-space(text())={literal}]"
        f"/ancestor::*[.//*[contains(normalize-space(text()), {add})]][1]"
    )


def column_by_title(title: str) -> Locator:
    return By.XPATH, _column_xpath(title)


def add_task_button(column_title: str) -> Locator:
    """Кнопка «Добавить задачу» внутри нужной колонки."""
    add = xpath_literal(ADD_TASK_TEXT)
    return (
        By.XPATH,
        _column_xpath(column_title)
        + f"//*[contains(normalize-space(text()), {add})]",
    )


class AuthLocators:
    """Страница входа и восстановления пароля."""

    EMAIL_INPUT: Locator = (
        By.CSS_SELECTOR,
        "input[type='email'], input[name='email'], input[name='login']",
    )
    PASSWORD_INPUT: Locator = (By.CSS_SELECTOR, "input[type='password']")
    SUBMIT_BUTTON: Locator = (
        By.XPATH,
        "//button[@type='submit'] | //*[normalize-space(text())='Войти']",
    )
    FORGOT_PASSWORD: Locator = by_any_text("Забыли пароль")
    RECOVERY_SUBMIT: Locator = (
        By.XPATH,
        "//button[contains(., 'Подтвердить') or contains(., 'Отправить')"
        " or contains(., 'Восстановить')]",
    )


class MainLocators:
    """Рабочее пространство: проекты, доски, колонки, задачи."""

    PROJECTS_SECTION: Locator = by_text("Проекты")
    ADD_PROJECT: Locator = by_any_text(
        "Добавить проект",
        "Создать проект",
        "Новый проект",
    )
    TITLE_INPUT: Locator = (
        By.XPATH,
        "//input[contains(@placeholder, 'азвание')]"
        " | //textarea[contains(@placeholder, 'азвание')]",
    )
    SAVE_BUTTON: Locator = (
        By.XPATH,
        "//button[normalize-space(.)='Сохранить'"
        " or normalize-space(.)='Создать'"
        " or normalize-space(.)='Добавить']",
    )
    ADD_TASK: Locator = by_any_text(ADD_TASK_TEXT)
    COMPLETE_TASK: Locator = by_any_text("Выполнена", "Завершить", "Готово")
    CONFIRM_BUTTON: Locator = (
        By.XPATH,
        "//*[@role='dialog' or contains(@class, 'modal')]"
        "//button[contains(., 'Удалить') or contains(., 'Да')]",
    )


class CommonLocators:
    """Общие локаторы для базовой страницы."""

    EDITABLE_FIELDS: Locator = (
        By.CSS_SELECTOR,
        "textarea, input[type='text'], [contenteditable='true']",
    )
    # Кнопка «три точки» рядом с элементом (ищется от элемента вверх).
    MORE_BUTTON_NEAR: Locator = (
        By.XPATH,
        "./ancestor::*[position() <= 4]//*[contains(@class, 'more')"
        " or contains(@class, 'dots') or contains(@class, 'menu')]",
    )
