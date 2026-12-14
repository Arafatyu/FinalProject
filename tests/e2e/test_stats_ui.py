# tests/e2e/test_stats_ui.py
import uuid

import pytest
import requests
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e

PASSWORD = "SecurePass123!"


def _create_user_and_token(base_url: str) -> dict:
    suffix = uuid.uuid4().hex[:10]
    user = {
        "username": f"user_{suffix}",
        "email": f"user_{suffix}@example.com",
        "first_name": "Test",
        "last_name": "User",
        "password": PASSWORD,
        "confirm_password": PASSWORD,
    }
    assert requests.post(f"{base_url}auth/register", json=user, timeout=10).status_code == 201
    login = requests.post(
        f"{base_url}auth/login",
        json={"username": user["username"], "password": PASSWORD},
        timeout=10,
    )
    assert login.status_code == 200, login.text
    return login.json()


@pytest.fixture
def tokens(fastapi_server: str) -> dict:
    return _create_user_and_token(fastapi_server)


@pytest.fixture
def dashboard(page: Page, fastapi_server: str, tokens: dict) -> Page:
    page.goto(f"{fastapi_server}login")
    page.evaluate(
        """(t) => {
            localStorage.setItem('access_token', t.access_token);
            localStorage.setItem('refresh_token', t.refresh_token);
            localStorage.setItem('username', t.username);
        }""",
        tokens,
    )
    page.goto(f"{fastapi_server}dashboard")
    return page


def _add(page: Page, calc_type: str, inputs: str):
    page.select_option("#calcType", calc_type)
    page.fill("#calcInputs", inputs)
    page.click("#calculationForm button[type=submit]")


# ---------------------------------------------------------------- positive --
def test_stats_empty_state(dashboard: Page):
    expect(dashboard.locator("#statsTotal")).to_have_text("0")
    expect(dashboard.locator("#statsMostUsed")).to_have_text("—")


def test_stats_update_after_adding_calculations(dashboard: Page):
    _add(dashboard, "addition", "1, 2")
    expect(dashboard.locator("#statsTotal")).to_have_text("1")
    _add(dashboard, "addition", "10, 20, 30")
    expect(dashboard.locator("#statsTotal")).to_have_text("2")
    _add(dashboard, "multiplication", "3, 4")
    expect(dashboard.locator("#statsTotal")).to_have_text("3")

    expect(dashboard.locator("#statsMostUsed")).to_have_text("addition")
    expect(dashboard.locator("#statsAvgOperands")).to_have_text("2.3333")
    expect(dashboard.locator("#statsMin")).to_have_text("3")
    expect(dashboard.locator("#statsMax")).to_have_text("60")
    expect(dashboard.locator("#statsByType")).to_contain_text("addition: 2")
    expect(dashboard.locator("#statsByType")).to_contain_text("multiplication: 1")


def test_stats_update_after_delete(dashboard: Page):
    _add(dashboard, "subtraction", "9, 4")
    expect(dashboard.locator("#statsTotal")).to_have_text("1")

    dashboard.once("dialog", lambda dialog: dialog.accept())
    dashboard.locator("#calculationsTable tr", has_text="Subtraction").get_by_role("button", name="Delete").click()
    expect(dashboard.locator("#statsTotal")).to_have_text("0")


# ---------------------------------------------------------------- negative --
def test_invalid_calculation_does_not_change_stats(dashboard: Page):
    _add(dashboard, "addition", "abc")
    expect(dashboard.locator("#errorMessage")).to_contain_text("at least two valid numbers")
    expect(dashboard.locator("#statsTotal")).to_have_text("0")


def test_stats_api_requires_token(fastapi_server: str):
    assert requests.get(f"{fastapi_server}calculations/stats", timeout=10).status_code == 401


def test_stats_are_isolated_between_users(fastapi_server: str, tokens: dict):
    headers_a = {"Authorization": f"Bearer {tokens['access_token']}"}
    requests.post(
        f"{fastapi_server}calculations",
        json={"type": "addition", "inputs": [1, 2]},
        headers=headers_a,
        timeout=10,
    )
    other = _create_user_and_token(fastapi_server)
    headers_b = {"Authorization": f"Bearer {other['access_token']}"}
    stats_b = requests.get(f"{fastapi_server}calculations/stats", headers=headers_b, timeout=10).json()
    assert stats_b["total_calculations"] == 0