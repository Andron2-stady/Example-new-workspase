import yaml
import pytest
from typing import Dict, Any

@pytest.fixture(scope="session")
def config() -> Dict[str, Any]:
    with open("config/settings.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)

@pytest.fixture(scope="session")
def base_url(config) -> str:
    return config["base_url"]

@pytest.fixture(scope="session")
def auth_payload(config) -> dict:
    return {
        "login": config["auth"]["login"],
        "password": config["auth"]["password"],
        "companyId": config["auth"]["companyId"],
    }

@pytest.fixture(scope="session")
def auth_token(base_url: str, auth_payload: dict) -> str:
    """Получение токена один раз на сессию."""
    import requests
    resp = requests.post(f"{base_url}/auth/keys", json=auth_payload)
    assert resp.status_code == 201, f"Auth failed: {resp.text}"
    return resp.json()["key"]

@pytest.fixture
def headers(auth_token: str) -> dict:
    return {"Authorization": f"Bearer {
        auth_token}", "Content-Type": "application/json"}

@pytest.fixture(scope="function")
def driver() -> WebDriver:
    browser = webdriver.Chrome()
    browser.maximize_window()

    try:
        auth = AuthPage(browser)
        auth.open()
        auth.send_login()
        auth.click_button()
        yield browser
    finally:
        browser.quit()
