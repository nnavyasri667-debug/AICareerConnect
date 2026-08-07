"""
tests/test_dashboard.py — Dashboard Tests
============================================
Tests for the dashboard page and API endpoints.
"""

import json


class TestDashboardPage:
    """Test the dashboard page."""

    def test_dashboard_requires_login(self, client):
        """GET / should redirect unauthenticated users."""
        response = client.get("/")
        assert response.status_code in (302, 303, 401)

    def test_dashboard_loads_for_auth_user(self, auth_client):
        """GET / should return 200 for authenticated users."""
        response = auth_client.get("/")
        assert response.status_code == 200
        assert b"Dashboard" in response.data


class TestDashboardAPI:
    """Test the dashboard JSON API endpoints."""

    def test_stats_api(self, auth_client):
        """GET /api/dashboard/stats should return stats JSON."""
        response = auth_client.get("/api/dashboard/stats")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "total_conversations" in data
        assert "total_sessions" in data

    def test_activity_api(self, auth_client):
        """GET /api/dashboard/activity should return timeline data."""
        response = auth_client.get("/api/dashboard/activity")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "labels" in data
        assert "data" in data

    def test_skills_api(self, auth_client):
        """GET /api/dashboard/skills should return skill breakdown."""
        response = auth_client.get("/api/dashboard/skills")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "labels" in data

    def test_career_insights_api(self, auth_client):
        """GET /api/dashboard/career-insights should return insights."""
        response = auth_client.get("/api/dashboard/career-insights")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "profiles" in data

    def test_apis_require_auth(self, client):
        """Dashboard APIs should reject unauthenticated requests."""
        endpoints = [
            "/api/dashboard/stats",
            "/api/dashboard/activity",
            "/api/dashboard/skills",
            "/api/dashboard/career-insights",
        ]
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code in (302, 303, 401), f"{endpoint} should require auth"
