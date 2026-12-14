"""Клиент REST API YouGile v2."""
from typing import Any

import requests
from requests import Response
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class YougileApi:
    """Обёртка над запросами к YouGile API."""

    def __init__(
        self,
        base_url: str,
        token: str = "",
        timeout: float = 15,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        # У YouGile есть лимит запросов в минуту. При ответе 429
        # запрос автоматически повторяется с нарастающей паузой.
        retry = Retry(
            total=4,
            status_forcelist=[429],
            allowed_methods=None,
            backoff_factor=5,
            raise_on_status=False,
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def _request(self, method: str, path: str, **kwargs: Any) -> Response:
        return self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.timeout,
            **kwargs,
        )

    # --- Авторизация ---

    def create_key(
        self,
        login: str,
        password: str,
        company_id: str,
    ) -> Response:
        payload = {
            "login": login,
            "password": password,
            "companyId": company_id,
        }
        return self._request("POST", "/auth/keys", json=payload)

    def delete_key(self, key: str) -> Response:
        return self._request("DELETE", f"/auth/keys/{key}")

    # --- Проекты ---

    def get_projects(self) -> Response:
        return self._request("GET", "/projects")

    def create_project(self, title: str) -> Response:
        return self._request("POST", "/projects", json={"title": title})

    def get_project(self, project_id: str) -> Response:
        return self._request("GET", f"/projects/{project_id}")

    def update_project(
        self,
        project_id: str,
        payload: dict[str, Any],
    ) -> Response:
        return self._request("PUT", f"/projects/{project_id}", json=payload)

    # --- Доски и колонки ---

    def get_boards(self) -> Response:
        return self._request("GET", "/boards")

    def create_board(self, title: str, project_id: str) -> Response:
        payload = {"title": title, "projectId": project_id}
        return self._request("POST", "/boards", json=payload)

    def create_column(
        self,
        title: str,
        board_id: str,
        color: int = 4,
    ) -> Response:
        payload = {"title": title, "boardId": board_id, "color": color}
        return self._request("POST", "/columns", json=payload)

    # --- Задачи ---

    def create_task(self, payload: dict[str, Any]) -> Response:
        return self._request("POST", "/tasks", json=payload)

    def get_task(self, task_id: str) -> Response:
        return self._request("GET", f"/tasks/{task_id}")

    def update_task(self, task_id: str, payload: dict[str, Any]) -> Response:
        return self._request("PUT", f"/tasks/{task_id}", json=payload)

    def get_task_list(self, column_id: str) -> Response:
        params = {"columnId": column_id}
        return self._request("GET", "/task-list", params=params)
