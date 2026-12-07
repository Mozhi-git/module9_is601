import uuid

import pytest
from playwright.sync_api import expect


BASE_URL = "http://127.0.0.1:8000"
PASSWORD = "TestPass123!"


def make_user(prefix):
    unique = uuid.uuid4().hex[:8]

    return {
        "username": f"{prefix}_{unique}",
        "email": f"{prefix}_{unique}@example.com",
        "password": PASSWORD,
    }


def register_and_login(page, user):
    page.goto(f"{BASE_URL}/register")

    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#password", user["password"])
    page.fill("#confirm-password", user["password"])

    page.click('button[type="submit"]')

    expect(page.locator("#message")).to_have_text(
        "Registration successful!"
    )

    page.goto(f"{BASE_URL}/login")

    page.fill("#email", user["email"])
    page.fill("#password", user["password"])

    page.click('button[type="submit"]')

    page.wait_for_url("**/calculations-page")

    token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert token is not None

    return token


@pytest.mark.e2e
def test_calculation_bread_flow(page, fastapi_server):
    user = make_user("bread")
    register_and_login(page, user)

    # ADD
    page.fill("#a", "10")
    page.fill("#b", "5")
    page.select_option("#type", "Add")

    page.click("#submit-button")

    expect(page.locator("#message")).to_have_text(
        "Calculation created successfully."
    )

    row = page.locator("#calculations-body tr").last

    expect(row.locator("td").nth(1)).to_have_text("10")
    expect(row.locator("td").nth(2)).to_have_text("5")
    expect(row.locator("td").nth(3)).to_have_text("Add")
    expect(row.locator("td").nth(4)).to_have_text("15")

    # READ
    row.locator('button[data-action="read"]').click()

    expect(page.locator("#detail-card")).to_be_visible()
    expect(page.locator("#detail-a")).to_have_text("10")
    expect(page.locator("#detail-b")).to_have_text("5")
    expect(page.locator("#detail-type")).to_have_text("Add")
    expect(page.locator("#detail-result")).to_have_text("15")

    # EDIT
    row.locator('button[data-action="edit"]').click()

    expect(page.locator("#form-title")).to_have_text(
        "Edit Calculation"
    )

    page.fill("#a", "20")
    page.fill("#b", "4")
    page.select_option("#type", "Sub")

    page.click("#submit-button")

    expect(page.locator("#message")).to_have_text(
        "Calculation updated successfully."
    )

    updated_row = page.locator("#calculations-body tr").last

    expect(updated_row.locator("td").nth(1)).to_have_text("20")
    expect(updated_row.locator("td").nth(2)).to_have_text("4")
    expect(updated_row.locator("td").nth(3)).to_have_text("Sub")
    expect(updated_row.locator("td").nth(4)).to_have_text("16")

    # DELETE
    updated_row.locator('button[data-action="delete"]').click()

    expect(page.locator("#message")).to_have_text(
        "Calculation deleted."
    )

    expect(page.locator("#calculations-body tr")).to_have_count(0)


@pytest.mark.e2e
def test_divide_by_zero_validation(page, fastapi_server):
    user = make_user("dividezero")
    register_and_login(page, user)

    page.fill("#a", "10")
    page.fill("#b", "0")
    page.select_option("#type", "Divide")

    page.click("#submit-button")

    expect(page.locator("#message")).to_have_text(
        "Cannot divide by zero."
    )

    expect(page.locator("#calculations-body tr")).to_have_count(0)


@pytest.mark.e2e
def test_calculations_page_requires_login(page, fastapi_server):
    page.goto(f"{BASE_URL}/calculations-page")

    page.wait_for_url("**/login")

    expect(page.locator("h1")).to_have_text("Login")


@pytest.mark.e2e
def test_invalid_token_returns_unauthorized(page, fastapi_server):
    response = page.request.get(
        f"{BASE_URL}/calculations",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status == 401

    data = response.json()

    assert data["error"] == (
        "Invalid or expired authentication token"
    )
