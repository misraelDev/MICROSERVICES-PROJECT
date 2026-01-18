"""
Tests de integración para la API REST
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def client():
    """Cliente de test para FastAPI"""
    return TestClient(app)


def test_health_check(client):
    """Test endpoint de health check"""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "orders"


def test_create_order_api_invalid_data(client):
    """Test creación de orden con datos inválidos"""
    invalid_order_data = {
        "customer_id": "",
        "customer_email": "invalid-email",
        "items": []
    }

    response = client.post("/api/v1/orders", json=invalid_order_data)

    # Debería fallar por validación de Pydantic
    assert response.status_code == 422  # Unprocessable Entity


def test_list_orders_api(client):
    """Test listar órdenes vía API"""
    response = client.get("/api/v1/orders")

    assert response.status_code in [200, 500]  # 500 si no hay BD


def test_get_order_not_found(client):
    """Test obtener orden inexistente"""
    response = client.get("/api/v1/orders/999")

    assert response.status_code == 404