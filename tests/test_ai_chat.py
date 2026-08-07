"""
tests/test_ai_chat.py — AI Chat Tests
=========================================
Tests for the AI chat endpoints — sending messages,
retrieving history, and session management.
"""

import json


class TestChatPage:
    """Test the chat page rendering."""

    def test_chat_page_requires_login(self, client):
        """GET /chat/ should redirect unauthenticated users."""
        response = client.get("/chat/")
        assert response.status_code in (302, 303, 401)

    def test_chat_page_loads_for_auth_user(self, auth_client):
        """GET /chat/ should return 200 for authenticated users."""
        response = auth_client.get("/chat/")
        assert response.status_code == 200
        assert b"AI Career Counselor" in response.data


class TestSendMessage:
    """Test the message sending API."""

    def test_send_empty_message(self, auth_client):
        """POST /chat/api/send with empty message should return 400."""
        response = auth_client.post(
            "/chat/api/send",
            data=json.dumps({"message": ""}),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_send_requires_auth(self, client):
        """POST /chat/api/send without auth should redirect/fail."""
        response = client.post(
            "/chat/api/send",
            data=json.dumps({"message": "Hello"}),
            content_type="application/json",
        )
        assert response.status_code in (302, 303, 401)


class TestChatHistory:
    """Test the history API."""

    def test_history_requires_auth(self, client):
        """GET /chat/api/history without auth should redirect/fail."""
        response = client.get("/chat/api/history")
        assert response.status_code in (302, 303, 401)

    def test_empty_history(self, auth_client):
        """GET /chat/api/history with no messages should return empty list."""
        response = auth_client.get("/chat/api/history")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert isinstance(data, list)


class TestNewSession:
    """Test the new session API."""

    def test_new_session(self, auth_client):
        """POST /chat/api/new-session should return a new session_id."""
        response = auth_client.post("/chat/api/new-session")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "session_id" in data
