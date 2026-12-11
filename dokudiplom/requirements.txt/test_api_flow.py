import uuid
from typing import Any
import pytest
import requests


class TestYougileAPI:
    @pytest.mark.parametrize("invalid_login", ["wrong@mail.ru", "", None])
    def test_negative_auth_invalid_login(self, base_url: str, auth_payload: dict, invalid_login: str):
        """Негативный тест: неверный логин."""
        payload = auth_payload.copy()
        payload["login"] = invalid_login
        r = requests.post(f"{base_url}/auth/keys", json=payload)
        assert r.status_code in (400, 401, 403)

    def test_create_project_and_get_by_id(self, base_url: str, headers: dict):
        """Позитивный сценарий: создать проект → получить по ID."""
        name = f"TestProject_{uuid.uuid4().hex[:8]}"
        create_resp = requests.post(
            f"{base_url}/projects",
            json={"name": name},
            headers=headers,
        )
        assert create_resp.status_code == 201
        proj_id = create_resp.json()["id"]

        get_resp = requests.get(f"{base_url}/projects/{proj_id}", headers=headers)
        assert get_resp.status_code == 200
        assert get_resp.json()["name"] == name

    def test_create_task_with_required_fields(self, base_url: str, headers: dict, project_id_fixture: str):
        """Создание задачи с обязательными полями."""
        task_name = f"Task_{uuid.uuid4().hex[:6]}"
        payload = {"title": task_name, "projectId": project_id_fixture}
        r = requests.post(f"{base_url}/tasks", json=payload, headers=headers)
        assert r.status_code == 201
        task_id = r.json()["id"]

        # проверка получения списка задач доски
        list_r = requests.get(f"{base_url}/boards/tasks", headers=headers)
        assert list_r.status_code == 200
        titles = [t["title"] for t in list_r.json()]
        assert task_name in titles

    def test_move_task_between_columns(self, base_url: str, headers: dict, task_id_fixture: str, column_ids_fixture: tuple):
        """Перемещение задачи в другую колонку."""
        from_col, to_col = column_ids_fixture
        move_payload = {"taskId": task_id_fixture, "columnId": to_col}
        r = requests.patch(f"{base_url}/tasks/move", json=move_payload, headers=headers)
        assert r.status_code == 200
        # опционально: проверить поле columnId у задачи через GET /tasks/{id}

    def test_update_tasks_list(self, base_url: str, headers: dict):
        """Обновление списка задач (PATCH)."""
        # пример обновления порядка или статуса нескольких задач
        update_payload = {"tasks": [{"id": "task_1", "order": 1}, {"id": "task_2", "order": 2}]}
        r = requests.patch(f"{base_url}/boards/tasks", json=update_payload, headers=headers)
        assert r.status_code == 200
