import pytest
from fastapi.testclient import TestClient
from api.main import app


@pytest.mark.parametrize("method,path", [
    ("GET", "/datasets"),
    ("GET", "/datasets/1"),
    ("POST", "/datasets/upload"),
    ("PUT", "/datasets/1"),
    ("DELETE", "/datasets/1"),
    ("GET", "/datasets/1/preview"),
    ("GET", "/datasets/1/download"),
    ("POST", "/query"),
    ("POST", "/query/demo"),
])
def test_legacy_route_is_disabled(method, path):
    with TestClient(app) as client:
        response = client.request(method, path)

        assert response.status_code == 503
        assert "disabled" in response.json()["detail"].lower()
