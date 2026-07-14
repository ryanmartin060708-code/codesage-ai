from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.user import User

def test_register_user(client: TestClient, db: Session):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@codesage.ai", "password": "securepassword"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@codesage.ai"
    assert "id" in data
    assert data["role"] == "admin" # first user registered is admin

def test_login_user(client: TestClient, db: Session):
    # Register first
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@codesage.ai", "password": "securepassword"}
    )
    
    # Login
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@codesage.ai", "password": "securepassword"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

def test_get_me(client: TestClient, db: Session):
    # Register and login to get token
    client.post(
        "/api/v1/auth/register",
        json={"email": "me@codesage.ai", "password": "securepassword"}
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "me@codesage.ai", "password": "securepassword"}
    )
    token = login_resp.json()["access_token"]
    
    # Access profile
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "me@codesage.ai"
