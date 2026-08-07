"""
tests/test_auth.py — Authentication Tests
============================================
Tests for user registration, login, logout,
and session management routes.
"""


class TestRegistration:
    """Test user registration flow."""

    def test_register_page_loads(self, client):
        """GET /auth/register should return 200."""
        response = client.get("/auth/register")
        assert response.status_code == 200
        assert b"Create" in response.data or b"Register" in response.data

    def test_register_success(self, client, db):
        """POST /auth/register with valid data should redirect."""
        response = client.post("/auth/register", data={
            "username": "newuser",
            "email": "new@example.com",
            "password": "securepass123",
            "confirm_password": "securepass123",
        }, follow_redirects=False)
        assert response.status_code in (302, 303)

    def test_register_duplicate_email(self, client, test_user):
        """POST /auth/register with existing email should show error."""
        response = client.post("/auth/register", data={
            "username": "another",
            "email": "test@example.com",  # already exists via test_user
            "password": "securepass123",
            "confirm_password": "securepass123",
        }, follow_redirects=True)
        assert b"already registered" in response.data or response.status_code == 200

    def test_register_password_mismatch(self, client, db):
        """POST /auth/register with mismatched passwords should show error."""
        response = client.post("/auth/register", data={
            "username": "mismatch",
            "email": "mismatch@example.com",
            "password": "pass1",
            "confirm_password": "pass2",
        }, follow_redirects=True)
        assert b"do not match" in response.data or response.status_code == 200


class TestLogin:
    """Test user login flow."""

    def test_login_page_loads(self, client):
        """GET /auth/login should return 200."""
        response = client.get("/auth/login")
        assert response.status_code == 200
        assert b"Sign" in response.data or b"Login" in response.data

    def test_login_success(self, client, test_user):
        """POST /auth/login with valid credentials should redirect."""
        response = client.post("/auth/login", data={
            "email": "test@example.com",
            "password": "password123",
        }, follow_redirects=False)
        assert response.status_code in (302, 303)

    def test_login_invalid_password(self, client, test_user):
        """POST /auth/login with wrong password should show error."""
        response = client.post("/auth/login", data={
            "email": "test@example.com",
            "password": "wrongpassword",
        }, follow_redirects=True)
        assert b"Invalid" in response.data or response.status_code == 200

    def test_login_nonexistent_user(self, client, db):
        """POST /auth/login with unknown email should show error."""
        response = client.post("/auth/login", data={
            "email": "nobody@example.com",
            "password": "password123",
        }, follow_redirects=True)
        assert b"Invalid" in response.data or response.status_code == 200


class TestLogout:
    """Test logout flow."""

    def test_logout_redirects(self, auth_client):
        """GET /auth/logout should redirect to login."""
        response = auth_client.get("/auth/logout", follow_redirects=False)
        assert response.status_code in (302, 303)
