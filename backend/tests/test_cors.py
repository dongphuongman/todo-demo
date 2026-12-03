"""Tests for CORS configuration."""

from __future__ import annotations


def test_cors_allows_frontend_origin(client) -> None:
    """Requests from http://localhost:5173 receive CORS headers."""
    response = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_cors_preflight(client) -> None:
    """Preflight OPTIONS request from the frontend origin succeeds."""
    response = client.options(
        "/api/todos",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "POST" in response.headers.get("access-control-allow-methods", "")


def test_cors_rejects_unknown_origin(client) -> None:
    """Requests from an unlisted origin receive no allow-origin header."""
    response = client.get("/api/health", headers={"Origin": "http://evil.example.com"})
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
