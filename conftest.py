"""Общие фикстуры: настройки, API-клиент, тестовые данные и браузер.

Фикстура и создаёт данные, и убирает их после теста.
Тесты не зависят друг от друга и не вызывают чужие тесты.
"""
import os
import platform
from collections.abc import Generator
from uuid import uuid4

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from api.yougile_api import YougileApi
from config import DEFAULT_API_URL, DEFAULT_UI_URL, Settings, load_settings
from pages.auth import AuthPage
from pages.main import ProjectsPage


def unique(prefix: str) -> str:
    """Уникальное название, чтобы тесты не мешали друг другу."""
    return f"{prefix} {uuid4().hex[:8]}"


def _delete_project(api_client: YougileApi, project_id: str) -> None:
    """Пометить проект удалённым. Доски и задачи уходят вместе с ним."""
    response = api_client.update_project(project_id, {"deleted": True})
    if response.status_code != 200:
        raise RuntimeError(
            f"Не удалось удалить проект {project_id}: "
            f"{response.status_code} {response.text}"
        )


def pytest_sessionstart(session: pytest.Session) -> None:
    """Записать environment.properties в allure-results.

    В файл попадают только адреса и версии, без логина и пароля.
    """
    results = session.config.getoption("--alluredir", default=None)
    if not results:
        return
    # Импорт config уже вызвал load_dotenv(), переменные окружения на месте.
    environment = {
        "API_URL": os.getenv("YOUGILE_API_URL", DEFAULT_API_URL),
        "UI_URL": os.getenv("YOUGILE_UI_URL", DEFAULT_UI_URL),
        "Browser": "Chrome",
        "Headless": os.getenv("HEADLESS", "false"),
        "Python": platform.python_version(),
        "OS": platform.platform(),
    }
    lines = [f"{name}={value}" for name, value in environment.items()]
    results_dir = session.config.rootpath / results
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "environment.properties").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


# --- Настройки и API ---


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Настройки из .env. Один раз на весь прогон."""
    return load_settings()


@pytest.fixture(scope="session")
def api_key(settings: Settings) -> Generator[str, None, None]:
    """Ключ API на время прогона. После прогона ключ удаляется.

    scope="session": один вход на все тесты.
    Иначе каждый тест заново получает ключ и быстрее упирается в лимит.
    """
    client = YougileApi(settings.api_url, timeout=settings.timeout)
    response = client.create_key(
        settings.login,
        settings.password,
        settings.company_id,
    )
    assert response.status_code == 201, (
        f"Не удалось получить ключ API: {response.status_code} {response.text}"
    )
    key = response.json()["key"]
    yield key
    authed = YougileApi(settings.api_url, key, settings.timeout)
    deleted = authed.delete_key(key)
    if deleted.status_code != 200:
        raise RuntimeError(
            f"Не удалось удалить ключ API: "
            f"{deleted.status_code} {deleted.text}"
        )


@pytest.fixture(scope="session")
def api_client(settings: Settings, api_key: str) -> YougileApi:
    """Клиент API с уже полученным ключом."""
    return YougileApi(settings.api_url, api_key, settings.timeout)


@pytest.fixture
def anonymous_client(settings: Settings) -> YougileApi:
    """Клиент API без ключа. Нужен для проверок входа."""
    return YougileApi(settings.api_url, timeout=settings.timeout)


@pytest.fixture
def created_keys(
    settings: Settings,
) -> Generator[list[str], None, None]:
    """Ключи, которые тест создал сам. После теста они удаляются."""
    keys: list[str] = []
    yield keys
    for key in keys:
        client = YougileApi(settings.api_url, key, settings.timeout)
        client.delete_key(key)


@pytest.fixture(scope="session")
def user_id(api_client: YougileApi, settings: Settings) -> str:
    """id текущего пользователя.

    Его передают при создании проекта, чтобы проект был виден в UI
    этому же аккаунту.
    """
    found = api_client.find_user_id(settings.login)
    assert found, f"Пользователь {settings.login} не найден через API"
    return found


@pytest.fixture
def project_ids(api_client: YougileApi) -> Generator[list[str], None, None]:
    """id проектов, созданных прямо в тесте. После теста проекты удаляются."""
    ids: list[str] = []
    yield ids
    for project_id in ids:
        _delete_project(api_client, project_id)


@pytest.fixture
def project(
    api_client: YougileApi,
    user_id: str,
) -> Generator[dict[str, str], None, None]:
    """Готовый проект для тестов, которым он нужен как предусловие.

    Это не проверка создания: создание проверяет отдельный тест.
    Здесь проект — подготовка. После теста он удаляется.
    """
    title = unique("Autotest project")
    response = api_client.create_project(title, {user_id: "admin"})
    assert response.status_code == 201, (
        f"Не удалось создать проект: {response.status_code} {response.text}"
    )
    project_id = response.json()["id"]
    yield {"id": project_id, "title": title}
    _delete_project(api_client, project_id)


@pytest.fixture
def board(
    api_client: YougileApi,
    project: dict[str, str],
) -> dict[str, str]:
    """Доска внутри проекта из фикстуры project."""
    title = unique("Autotest board")
    response = api_client.create_board(title, project["id"])
    assert response.status_code == 201, (
        f"Не удалось создать доску: {response.status_code} {response.text}"
    )
    return {"id": response.json()["id"], "title": title}


@pytest.fixture
def column(api_client: YougileApi, board: dict[str, str]) -> dict[str, str]:
    """Колонка на доске из фикстуры board."""
    title = unique("Autotest column")
    response = api_client.create_column(title, board["id"])
    assert response.status_code == 201, (
        f"Не удалось создать колонку: {response.status_code} {response.text}"
    )
    return {"id": response.json()["id"], "title": title}


@pytest.fixture
def task(
    api_client: YougileApi,
    column: dict[str, str],
) -> dict[str, str]:
    """Задача в колонке. Удаляется вместе с проектом."""
    title = unique("Autotest task")
    response = api_client.create_task(
        {"title": title, "columnId": column["id"]},
    )
    assert response.status_code == 201, (
        f"Не удалось создать задачу: {response.status_code} {response.text}"
    )
    return {"id": response.json()["id"], "title": title}


# --- Браузер ---


@pytest.fixture
def driver(settings: Settings) -> Generator[WebDriver, None, None]:
    """Chrome на один тест. Драйвер скачивает Selenium Manager.

    Менеджер паролей Chrome выключен: его окно перекрывает форму входа.
    """
    options = webdriver.ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
        },
    )
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def auth_page(driver: WebDriver, settings: Settings) -> AuthPage:
    """Страница входа. Сама ещё ничего не открывает."""
    return AuthPage(driver, settings.ui_url, settings.ui_timeout)


@pytest.fixture
def projects_page(auth_page: AuthPage, settings: Settings) -> ProjectsPage:
    """Рабочее пространство после успешного входа.

    Это предусловие UI-тестов про проект и задачу, а не отдельная проверка.
    Проверка входа живёт в своём тесте.
    """
    auth_page.open()
    auth_page.login(settings.login, settings.password)
    assert auth_page.is_workspace_opened(), "Не удалось войти в YouGile"
    return ProjectsPage(auth_page.driver, settings.ui_timeout)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
) -> Generator[None, None, None]:
    """При падении UI-теста приложить скриншот к отчёту Allure."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    browser = item.funcargs.get("driver")
    if browser is None:
        return
    allure.attach(
        browser.get_screenshot_as_png(),
        name="screenshot",
        attachment_type=allure.attachment_type.PNG,
    )
