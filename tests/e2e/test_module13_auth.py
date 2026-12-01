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


@pytest.mark.e2e
def test_valid_registration(page, fastapi_server):
    user = make_user("register")

    page.goto(f"{BASE_URL}/register")

    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#password", user["password"])
    page.fill("#confirm-password", user["password"])

    page.click('button[type="submit"]')

    expect(page.locator("#message")).to_have_text(
        "Registration successful!"
    )


@pytest.mark.e2e
def test_valid_login(page, fastapi_server):
    user = make_user("login")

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

    expect(page.locator("#message")).to_have_text(
        "Login successful!"
    )

    token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert token is not None
    assert token.startswith("eyJ")


@pytest.mark.e2e
def test_registration_short_password(page, fastapi_server):
    user = make_user("shortpass")

    page.goto(f"{BASE_URL}/register")

    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#password", "short")
    page.fill("#confirm-password", "short")

    page.click('button[type="submit"]')

    validation_message = page.locator("#password").evaluate(
        "element => element.validationMessage"
    )

    assert validation_message != ""


@pytest.mark.e2e
def test_login_wrong_password(page, fastapi_server):
    user = make_user("wrongpass")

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
    page.fill("#password", "WrongPass999!")
    page.click('button[type="submit"]')

    expect(page.locator("#message")).to_have_text(
        "Invalid username or password"
    )
