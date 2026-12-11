"""Общие фикстуры проекта."""
from collections.abc import Generator
from uuid import uuid4

import pytest

from yougile_api import YougileApi
from config import Settings, load_settings


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Настройки из .env."""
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
        f"Не удалось получить ключ API: статус {response.status_code}"
    )
    key = response.json()["key"]
    yield key
    client.delete_key(key)


@pytest.fixture
def api_client(settings: Settings, api_key: str) -> YougileApi:
    """Клиент API с валидным ключом."""
    return YougileApi(settings.api_url, api_key, settings.timeout)


@pytest.fixture
def anonymous_client(settings: Settings) -> YougileApi:
    """Клиент API без ключа."""
    return YougileApi(settings.api_url, timeout=settings.timeout)


@pytest.fixture
def project(api_client: YougileApi) -> Generator[dict[str, str], None, None]:
    """Тестовый проект; после теста помечается удалённым."""
    title = f"Autotest project {uuid4().hex[:8]}"
    response = api_client.create_project(title)
    assert response.status_code == 201, response.text
    project_id = response.json()["id"]
    yield {"id": project_id, "title": title}
    api_client.update_project(project_id, {"deleted": True})


@pytest.fixture
def board_id(api_client: YougileApi, project: dict[str, str]) -> str:
    """Доска в тестовом проекте."""
    title = f"Autotest board {uuid4().hex[:8]}"
    response = api_client.create_board(title, project["id"])
    assert response.status_code == 201, response.text
    return response.json()["id"]


@pytest.fixture
def column_id(api_client: YougileApi, board_id: str) -> str:
    """Колонка на тестовой доске."""
    title = f"Autotest column {uuid4().hex[:8]}"
    response = api_client.create_column(title, board_id)
    assert response.status_code == 201, response.text
    return response.json()["id"]


@pytest.fixture
def task(api_client: YougileApi, column_id: str) -> dict[str, str]:
    """Задача в тестовой колонке."""
    title = f"Autotest task {uuid4().hex[:8]}"
    response = api_client.create_task({"title": title, "columnId": column_id})
    assert response.status_code == 201, response.text
    return {
        "id": response.json()["id"],
        "title": title,
        "column_id": column_id,
    }
