import os
import pytest
from fastapi.testclient import TestClient

# Set test environment variables before importing the application.
os.environ.setdefault("DATABASE_URL", "sqlite:///./nexora_test.db")
os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("HINDSIGHT_API_KEY", "test-key")
os.environ.setdefault("HINDSIGHT_BASE_URL", "http://localhost:9999")

from main import app

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_classify_validation(client):
    response = client.post("/classify", json={"message": ""})
    assert response.status_code == 422

def test_chat_validation(client):
    response = client.post("/chat", json={"customer_id": "c1", "message": ""})
    assert response.status_code == 422
