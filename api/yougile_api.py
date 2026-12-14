"""Клиент REST API YouGile v2.

Тесты вызывают эти методы и не собирают HTTP-запросы сами.
Так адрес, заголовки и повтор при лимите запросов живут в одном месте.
"""
from typing import Any

import allure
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
        """Сохранить адрес и, если передан, ключ авторизации.

        token пустой у клиента, который ещё только получает ключ.
        """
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
        """Выполнить один запрос и вернуть ответ как есть.

        Код статуса здесь не проверяется: это делает тест,
        потому что негативный сценарий как раз ждёт 401.
        """
        return self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.timeout,
            **kwargs,
        )

    @allure.step("Получить ключ API")
    def create_key(
        self,
        login: str,
        password: str,
        company_id: str,
    ) -> Response:
        """Запросить ключ по логину, паролю и id компании."""
        payload = {
            "login": login,
            "password": password,
            "companyId": company_id,
        }
        return self._request("POST", "/auth/keys", json=payload)

    @allure.step("Удалить ключ API")
    def delete_key(self, key: str) -> Response:
        """Удалить ранее выданный ключ."""
        return self._request("DELETE", f"/auth/keys/{key}")

    @allure.step("Найти id пользователя по e-mail")
    def find_user_id(self, login: str) -> str:
        """Вернуть id пользователя с таким e-mail или пустую строку.

        Список пользователей приходит страницами по 50 записей.
        next == False означает, что страниц больше нет.
        """
        wanted = login.strip().lower()
        offset = 0
        while True:
            response = self._request(
                "GET",
                "/users",
                params={"limit": 50, "offset": offset},
            )
            if response.status_code != 200:
                return ""
            body = response.json()
            for user in body.get("content", []):
                email = str(user.get("email", "")).strip().lower()
                if email == wanted:
                    return str(user["id"])
            paging = body.get("paging") or {}
            if not paging.get("next"):
                return ""
            offset = int(paging.get("offset", 0)) + int(
                paging.get("limit", 50),
            )

    @allure.step("Создать проект")
    def create_project(
        self,
        title: str,
        users: dict[str, str] | None = None,
    ) -> Response:
        """Создать проект.

        users связывает проект с людьми аккаунта, например
        {user_id: "admin"}. Без этого проект не появляется
        в списке у вошедшего пользователя, и UI-тест его не увидит.
        """
        payload: dict[str, Any] = {"title": title}
        if users:
            payload["users"] = users
        return self._request("POST", "/projects", json=payload)

    @allure.step("Пометить проект удалённым")
    def update_project(
        self,
        project_id: str,
        payload: dict[str, Any],
    ) -> Response:
        """Изменить проект. Для очистки передают {"deleted": True}."""
        return self._request("PUT", f"/projects/{project_id}", json=payload)

    @allure.step("Создать доску")
    def create_board(self, title: str, project_id: str) -> Response:
        """Создать доску внутри проекта."""
        payload = {"title": title, "projectId": project_id}
        return self._request("POST", "/boards", json=payload)

    @allure.step("Создать колонку")
    def create_column(
        self,
        title: str,
        board_id: str,
        color: int = 4,
    ) -> Response:
        """Создать колонку на доске. color — номер цвета YouGile."""
        payload = {"title": title, "boardId": board_id, "color": color}
        return self._request("POST", "/columns", json=payload)

    @allure.step("Создать задачу")
    def create_task(self, payload: dict[str, Any]) -> Response:
        """Создать задачу. В payload нужны title и columnId."""
        return self._request("POST", "/tasks", json=payload)
