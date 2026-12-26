import pytest

from fastapi.testclient import TestClient
from api.main import app


@pytest.mark.parametrize("path", [
    "/approvals/history",
    "/feedback",
    "/dashboard/metrics",
    "/history",
])
def test_private_endpoint_requires_bearer_token(path):
    with TestClient(app) as client:
        response = client.get(
            path,
            headers={
                "X-Request-ID": "unit-test-request"
            }
        )

        assert response.status_code == 401

        assert (
            response.headers["X-Request-ID"]
            == "unit-test-request"
        )

        assert response.json()["detail"] == (
            "Invalid or expired access token"
        )


def test_openapi_exposes_current_workspace_contract():
    paths = app.openapi()["paths"]

    required = {
        "/auth/register",
        "/auth/login",
        "/auth/forgot-password",
        "/auth/reset-password",
        "/auth/change-password",
        "/approvals/generate",
        "/approvals/history",
        "/approvals/{approval_id}",
        "/approvals/{approval_id}/edit",
        "/approvals/{approval_id}/decision",
        "/approvals/{approval_id}/execute",
        "/approvals/{approval_id}/result",
        "/approvals/{approval_id}/insights",
        "/approvals/{approval_id}/verify",
        "/feedback",
        "/feedback/{feedback_id}/embed",
        "/feedback/{feedback_id}/revoke",
        "/dashboard/monthly-revenue",
    }

    assert required <= set(paths)
