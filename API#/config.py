"""Настройки проекта и тестовые данные.

Секреты (логин, пароль, id компании) читаются из файла .env,
который не попадает в репозиторий.
"""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

DEFAULT_API_URL = "https://ru.yougile.com/api-v2"
DEFAULT_TIMEOUT = "15"

# Тестовые данные для негативных проверок
INVALID_TOKEN = "00000000-0000-0000-0000-000000000000"
WRONG_PASSWORD = "wrong-password-for-autotest"


@dataclass(frozen=True)
class Settings:
    """Настройки подключения к YouGile."""

    api_url: str
    login: str
    company_id: str
    timeout: float
    password: str = field(repr=False)


def get_env(name: str, default: str = "") -> str:
    """Вернуть переменную окружения или упасть с понятной ошибкой."""
    value = os.getenv(name, default)
    if not value:
        raise RuntimeError(
            f"Не задана переменная окружения {name}. "
            "Скопируйте .env.example в .env и заполните значения."
        )
    return value


def load_settings() -> Settings:
    """Собрать настройки из переменных окружения."""
    return Settings(
        api_url=get_env("YOUGILE_API_URL", DEFAULT_API_URL).rstrip("/"),
        login=get_env("YOUGILE_LOGIN"),
        company_id=get_env("YOUGILE_COMPANY_ID"),
        timeout=float(get_env("API_TIMEOUT", DEFAULT_TIMEOUT)),
        password=get_env("YOUGILE_PASSWORD"),
    )
