"""Общие фикстуры: настройки, API-клиент, тестовые данные, браузер,
файлы окружения и категорий для отчёта Allure."""
import os
import platform
import shutil
from collections.abc import Generator
from pathlib import Path
from uuid import uuid4

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from api.yougile_api import YougileApi
from config import (
    DEFAULT_API_URL,
    DEFAULT_UI_URL,
    Settings,
    load_env_file,
    load_settings,
)
from pages.auth import AuthPage
from pages.main import ProjectsPage

ROOT_DIR = Path(__file__).resolve().parent
ALLURE_CATEGORIES = ROOT_DIR / "allure" / "categories.json"


def unique(prefix: str) -> str:
    """Уникальное название, чтобы тесты не мешали друг другу."""
    return f"{prefix} {uuid4().hex[:8]}"


# --- Файлы для отчёта Allure ---


def pytest_sessionstart(session: pytest.Session) -> None:
    """Записать environment.properties и categories.json в allure-results.

    В файл окружения попадают только адреса и версии, без секретов.
    """
    results = session.config.getoption("--alluredir", default=None)
    if not results:
        return
    results_dir = Path(results)
    results_dir.mkdir(parents=True, exist_ok=True)
    load_env_file()
    environment = {
        "API_URL": os.getenv("YOUGILE_API_URL", DEFAULT_API_URL),
        "UI_URL": os.getenv("YOUGILE_UI_URL", DEFAULT_UI_URL),
        "Browser": "Chrome",
        "Headless": os.getenv("HEADLESS", "false"),
        "Python": platform.python_version(),
        "OS": platform.platform(),
    }
    lines = [f"{name}={value}" for name, value in environment.items()]
    (results_dir / "environment.properties").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )
    if ALLURE_CATEGORIES.exists():
        shutil.copy(ALLURE_CATEGORIES, results_dir / "categories.json")


# --- Настройки и API ---


@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture(scope="session")
def api_key(settings: Settings) -> Generator[str, None, None]:
    """Ключ API на время прогона; после прогона ключ удаляется."""
    client = YougileApi(settings.api_url, timeout=settings.timeout)
    response = client.create_key(
        settings.login,
        settings.password,
        settings.company_id,
    )
    assert response.status_code == 201, (
        f"Не удалось получить ключ API: {response.status_code} "
        f"{response.text}"
    )
    key = response.json()["key"]
    yield key
    client.delete_key(key)


@pytest.fixture(scope="session")
def api_client(settings: Settings, api_key: str) -> YougileApi:
    """Клиент API с валидным ключом."""
    return YougileApi(settings.api_url, api_key, settings.timeout)


@pytest.fixture
def anonymous_client(settings: Settings) -> YougileApi:
    """Клиент API без ключа."""
    return YougileApi(settings.api_url, timeout=settings.timeout)


@pytest.fixture(scope="session")
def user_id(api_client: YougileApi, settings: Settings) -> str:
    """id текущего пользователя — нужен, чтобы видеть проект в UI."""
    found = api_client.find_user_id(settings.login)
    assert found, f"Пользователь {settings.login} не найден через API"
    return found


# --- Тестовые данные (создаются через API, удаляются после теста) ---


@pytest.fixture
def project(
    api_client: YougileApi,
    user_id: str,
) -> Generator[dict[str, str], None, None]:
    """Проект с доступом для текущего пользователя."""
    title = unique("Autotest project")
    response = api_client.create_project(title, {user_id: "admin"})
    assert response.status_code == 201, response.text
    project_id = response.json()["id"]
    yield {"id": project_id, "title": title}
    api_client.delete_project(project_id)


@pytest.fixture
def board(api_client: YougileApi, project: dict[str, str]) -> dict[str, str]:
    title = unique("Autotest board")
    response = api_client.create_board(title, project["id"])
    assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title}


@pytest.fixture
def board_id(board: dict[str, str]) -> str:
    return board["id"]


@pytest.fixture
def column(api_client: YougileApi, board_id: str) -> dict[str, str]:
    title = unique("Column A")
    response = api_client.create_column(title, board_id)
    assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title}


@pytest.fixture
def column_id(column: dict[str, str]) -> str:
    return column["id"]


@pytest.fixture
def second_column(api_client: YougileApi, board_id: str) -> dict[str, str]:
    title = unique("Column B")
    response = api_client.create_column(title, board_id)
    assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "title": title}


@pytest.fixture
def task(api_client: YougileApi, column: dict[str, str]) -> dict[str, str]:
    title = unique("Autotest task")
    response = api_client.create_task(
        {"title": title, "columnId": column["id"]},
    )
    assert response.status_code == 201, response.text
    return {
        "id": response.json()["id"],
        "title": title,
        "column_id": column["id"],
        "column_title": column["title"],
    }


# --- Браузер ---


@pytest.fixture
def driver(settings: Settings) -> Generator[WebDriver, None, None]:
    """Chrome; драйвер скачивает Selenium Manager (selenium>=4.6)."""
    options = webdriver.ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def auth_page(driver: WebDriver, settings: Settings) -> AuthPage:
    return AuthPage(driver, settings.ui_url, settings.ui_timeout)


@pytest.fixture
def projects_page(auth_page: AuthPage, settings: Settings) -> ProjectsPage:
    """Страница после входа в YouGile."""
    with allure.step("Предусловие: войти в YouGile"):
        auth_page.open()
        auth_page.login(settings.login, settings.password)
        assert auth_page.is_workspace_opened(), "Не удалось войти в YouGile"
    return ProjectsPage(auth_page.driver, settings.ui_timeout)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    """При падении UI-теста приложить скриншот к отчёту Allure."""
    report = yield
    if report.when == "call" and report.failed:
        browser = getattr(item, "funcargs", {}).get("driver")
        if browser is not None:
            allure.attach(
                browser.get_screenshot_as_png(),
                name="screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
    return report
