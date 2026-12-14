"""Локаторы UI YouGile.

Все локаторы собраны здесь: если изменится вёрстка, правки
вносятся только в этот файл. Проверить локатор можно в браузере:
F12 -> Console -> $x("XPATH") или document.querySelectorAll("CSS").
"""
from selenium.webdriver.common.by import By

Locator = tuple[str, str]


def xpath_literal(text: str) -> str:
    """Собрать строку XPath так, чтобы кавычки в тексте не сломали запрос."""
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


class AuthLocators:
    """Страница входа."""

    EMAIL_INPUT: Locator = (By.CSS_SELECTOR, "input[type='email']")
    PASSWORD_INPUT: Locator = (By.CSS_SELECTOR, "input[type='password']")
    SUBMIT_BUTTON: Locator = (By.XPATH, "//*[normalize-space(text())='Войти']")


class MainLocators:
    """Доска проекта."""

    # Появляется, когда доска уже открыта, а не только её название в меню.
    ADD_TASK: Locator = (
        By.XPATH,
        "//*[normalize-space(text())='Добавить задачу']",
    )
