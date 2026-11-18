from fastapi.testclient import TestClient

from app.api.main import app

from unittest.mock import MagicMock, patch

from app.api import main


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_user():
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.__enter__.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor
    mock_cursor.__enter__.return_value = mock_cursor

    mock_cursor.fetchone.return_value = (
        10,
        "test_user",
        "test@example.com",
    )

    with patch(
        "app.api.main.get_db_connection",
        return_value=mock_connection,
    ):
        response = client.post(
            "/users",
            json={
                "username": "test_user",
                "email": "test@example.com",
            },
        )

    assert response.status_code == 200
    assert response.json() == {
        "id": 10,
        "username": "test_user",
        "email": "test@example.com",
    }

def test_create_user_invalid_email():
    response = client.post(
        "/users",
        json={
            "username": "test_user",
            "email": "invalid-email",
        },
    )

    assert response.status_code == 422

def test_create_and_get_user_with_database():
    # Create a user in the real test database
    create_response = client.post(
        "/users",
        json={
            "username": "integration_user",
            "email": "integration@example.com",
        },
    )

    assert create_response.status_code == 200

    created_user = create_response.json()
    assert created_user["username"] == "integration_user"
    assert created_user["email"] == "integration@example.com"

    # Read users from the real test database
    get_response = client.get("/users")

    assert get_response.status_code == 200

    users = get_response.json()

    assert any(
        user["id"] == created_user["id"]
        for user in users
    )