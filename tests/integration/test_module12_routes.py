import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_engine
from app.dependencies import get_db
from app.models import Base, Calculation, User
from main import app


@pytest.fixture
def api_client():
    engine = get_engine()

    with engine.connect() as check_connection:
        database_name = check_connection.scalar(
            select(func.current_database())
        )

    if database_name != "module10_test_db":
        engine.dispose()
        raise RuntimeError("Not connected to test database")

    Base.metadata.create_all(bind=engine)

    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, session
    finally:
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def register_and_login(
    client,
    username,
    email,
    password="TestPass123!",
):
    register_response = client.post(
        "/users/register",
        json={
            "username": username,
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/users/login",
        json={
            "username": username,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}",
    }

    return register_response.json(), headers


def test_register_and_login(api_client):
    client, db = api_client

    register_response = client.post(
        "/users/register",
        json={
            "username": "module12test",
            "email": "module12test@example.com",
            "password": "TestPass123!",
        },
    )

    assert register_response.status_code == 201
    assert register_response.json()["username"] == "module12test"
    assert "password" not in register_response.json()
    assert "password_hash" not in register_response.json()

    user = db.scalar(
        select(User).where(User.username == "module12test")
    )

    assert user is not None
    assert user.password_hash != "TestPass123!"

    login_response = client.post(
        "/users/login",
        json={
            "username": "module12test",
            "password": "TestPass123!",
        },
    )

    assert login_response.status_code == 200
    assert login_response.json()["message"] == "Login successful"
    assert login_response.json()["access_token"]

    wrong_password = client.post(
        "/users/login",
        json={
            "username": "module12test",
            "password": "WrongPassword123!",
        },
    )

    assert wrong_password.status_code == 401


def test_calculation_bread_flow(api_client):
    client, db = api_client

    user, headers = register_and_login(
        client,
        "calcuser",
        "calcuser@example.com",
    )

    create_response = client.post(
        "/calculations",
        headers=headers,
        json={
            "a": 10,
            "b": 5,
            "type": "Add",
        },
    )

    assert create_response.status_code == 201

    calculation_id = create_response.json()["id"]

    assert create_response.json()["result"] == 15
    assert create_response.json()["user_id"] == user["id"]

    saved = db.get(Calculation, calculation_id)

    assert saved is not None
    assert saved.result == 15
    assert saved.user_id == user["id"]

    browse_response = client.get(
        "/calculations",
        headers=headers,
    )

    assert browse_response.status_code == 200

    assert any(
        item["id"] == calculation_id
        for item in browse_response.json()
    )

    assert all(
        item["user_id"] == user["id"]
        for item in browse_response.json()
    )

    read_response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers,
    )

    assert read_response.status_code == 200
    assert read_response.json()["id"] == calculation_id

    update_response = client.put(
        f"/calculations/{calculation_id}",
        headers=headers,
        json={
            "a": 20,
            "b": 4,
            "type": "Sub",
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["result"] == 16
    assert update_response.json()["user_id"] == user["id"]

    delete_response = client.delete(
        f"/calculations/{calculation_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    missing_response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers,
    )

    assert missing_response.status_code == 404


def test_invalid_calculation_data(api_client):
    client, _ = api_client

    _, headers = register_and_login(
        client,
        "invalidtest",
        "invalidtest@example.com",
    )

    response = client.post(
        "/calculations",
        headers=headers,
        json={
            "a": 10,
            "b": 0,
            "type": "Divide",
        },
    )

    assert response.status_code == 400
    assert "error" in response.json()


def test_calculations_require_authentication(api_client):
    client, _ = api_client

    response = client.get("/calculations")

    assert response.status_code == 401


def test_user_cannot_access_another_users_calculation(api_client):
    client, _ = api_client

    user_one, headers_one = register_and_login(
        client,
        "owneruser",
        "owneruser@example.com",
    )

    _, headers_two = register_and_login(
        client,
        "otheruser",
        "otheruser@example.com",
    )

    create_response = client.post(
        "/calculations",
        headers=headers_one,
        json={
            "a": 8,
            "b": 2,
            "type": "Multiply",
        },
    )

    assert create_response.status_code == 201
    assert create_response.json()["user_id"] == user_one["id"]

    calculation_id = create_response.json()["id"]

    read_response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers_two,
    )

    assert read_response.status_code == 404

    update_response = client.put(
        f"/calculations/{calculation_id}",
        headers=headers_two,
        json={
            "a": 100,
            "b": 5,
            "type": "Add",
        },
    )

    assert update_response.status_code == 404

    delete_response = client.delete(
        f"/calculations/{calculation_id}",
        headers=headers_two,
    )

    assert delete_response.status_code == 404

    browse_response = client.get(
        "/calculations",
        headers=headers_two,
    )

    assert browse_response.status_code == 200

    assert all(
        item["id"] != calculation_id
        for item in browse_response.json()
    )
