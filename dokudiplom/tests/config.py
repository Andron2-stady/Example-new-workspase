"""Настройки проекта и тестовые данные.

Значения берутся из переменных окружения. Для удобства лучше
записать в файл .env в корне проекта: он читается автоматически
и не попадает в репозиторий (см. .gitignore).
"""
import os
from dataclasses import dataclass, field
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent / ".env"

DEFAULT_API_URL = "https://ru.yougile.com/api-v2"
DEFAULT_UI_URL = "https://ru.yougile.com/team/"
DEFAULT_API_TIMEOUT = "15"
DEFAULT_UI_TIMEOUT = "20"

# Тестовые данные для негативных проверок
INVALID_TOKEN = "00000000-0000-0000-0000-000000000000"
WRONG_PASSWORD = "wrong-password-for-autotest"
UNKNOWN_EMAIL = "no-such-user-autotest@example.com"


@dataclass(frozen=True)
class Settings:
    """Настройки подключения к YouGile."""

    api_url: str
    ui_url: str
    login: str
    company_id: str
    timeout: float
    ui_timeout: float
    headless: bool
    password: str = field(repr=False)


def load_env_file(path: Path = ENV_FILE) -> None:
    """Загрузить переменные из .env, не перезаписывая уже заданные."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


def get_env(name: str, default: str = "") -> str:
    """здесь вернуть переменную окружения или упасть с понятной ошибкой."""
    value = os.getenv(name, default)
    if not value:
        raise RuntimeError(
            f"Не задана переменная окружения {name}. "
            "Скопируйте .env.example в .env и заполните значения."
        )
    return value


def load_settings() -> Settings:
    """Собрать настройки из переменных окружения и файла .env."""
    load_env_file()
    headless = get_env("HEADLESS", "false").lower() in ("1", "true", "yes")
    return Settings(
        api_url=get_env("YOUGILE_API_URL", DEFAULT_API_URL).rstrip("/"),
        ui_url=get_env("YOUGILE_UI_URL", DEFAULT_UI_URL),
        login=get_env("YOUGILE_LOGIN"),
        company_id=get_env("YOUGILE_COMPANY_ID"),
        timeout=float(get_env("API_TIMEOUT", DEFAULT_API_TIMEOUT)),
        ui_timeout=float(get_env("UI_TIMEOUT", DEFAULT_UI_TIMEOUT)),
        headless=headless,
        password=get_env("YOUGILE_PASSWORD"),
    )
