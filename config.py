"""Настройки проекта.

Секреты (логин, пароль, id компании) читаются из файла .env.
Этого файла нет в репозитории: его копируют из .env.example.
Адреса и таймауты можно не задавать — тогда берутся значения по умолчанию.
"""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv(".env")


DEFAULT_API_URL = "https://ru.yougile.com/api-v2"
DEFAULT_UI_URL = "https://ru.yougile.com/team/"
DEFAULT_TIMEOUT = "15"
DEFAULT_UI_TIMEOUT = "30"

# Заведомо неверный пароль для негативной проверки входа.
WRONG_PASSWORD = "wrong-password-for-autotest"


@dataclass(frozen=True)
class Settings:
    """Настройки подключения к YouGile.

    password спрятан из repr, чтобы пароль не попал в отчёт pytest.
    """

    api_url: str
    ui_url: str
    login: str
    company_id: str
    timeout: float
    ui_timeout: float
    headless: bool
    password: str = field(repr=False)


def get_env(name: str, default: str = "") -> str:
    """Вернуть переменную окружения или упасть с понятной ошибкой.

    default используется, только если переменной нет или она пустая.
    Для логина, пароля и id компании default не передают:
    без них тесты запускать нельзя.
    """
    value = os.getenv(name, default)
    if not value:
        raise RuntimeError(
            f"Не задана переменная окружения {name}. "
            "Скопируйте .env.example в .env и заполните значения."
        )
    return value


def env_flag(name: str, default: bool = False) -> bool:
    """Прочитать флаг из окружения: true/1/yes/on означают «да»."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    """Собрать настройки из переменных окружения."""
    return Settings(
        api_url=get_env("YOUGILE_API_URL", DEFAULT_API_URL).rstrip("/"),
        ui_url=get_env("YOUGILE_UI_URL", DEFAULT_UI_URL).rstrip("/"),
        login=get_env("YOUGILE_LOGIN"),
        company_id=get_env("YOUGILE_COMPANY_ID"),
        timeout=float(get_env("API_TIMEOUT", DEFAULT_TIMEOUT)),
        ui_timeout=float(get_env("UI_TIMEOUT", DEFAULT_UI_TIMEOUT)),
        headless=env_flag("HEADLESS"),
        password=get_env("YOUGILE_PASSWORD"),
    )
