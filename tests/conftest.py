import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key"
import pytest
from main import app, db

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client
        db.session.remove()
        db.drop_all()
@pytest.fixture
def auth_client(client):
    client.post(
        "/register",
        json={
            "username": "ujwal",
            "email": "ujwal@test.com",
            "password": "password123"
        }
    )
    response = client.post(
        "/login",
        json={
            "email": "ujwal@test.com",
            "password": "password123"
        }
    )
    token = response.json["access_token"]
    client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    return client