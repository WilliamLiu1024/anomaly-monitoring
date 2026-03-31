"""API tests."""

import pytest
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health():
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_health_detailed():
    """Test detailed health check."""
    response = client.get("/api/health/detailed")
    assert response.status_code == 200
    data = response.json()
    assert "gpu_available" in data


def test_get_detection_classes():
    """Test get detection classes endpoint."""
    response = client.get("/api/detect/classes")
    assert response.status_code == 200
    data = response.json()
    assert "classes" in data
    assert "anomaly_classes" in data
    assert len(data["classes"]) > 0


@pytest.mark.asyncio
async def test_detect_no_file():
    """Test detect endpoint without file."""
    response = client.post("/api/detect")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_detect_invalid_base64():
    """Test detect endpoint with invalid base64."""
    response = client.post(
        "/api/detect/base64",
        json={"image_data": "invalid_base64"},
    )
    assert response.status_code in [400, 422, 500]
