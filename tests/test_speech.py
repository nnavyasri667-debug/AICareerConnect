"""
tests/test_speech.py — Speech API Tests
==========================================
Tests for the STT and TTS endpoints.
"""

import json


class TestSpeechToText:
    """Test the STT endpoint."""

    def test_stt_requires_auth(self, client):
        """POST /speech/api/stt without auth should redirect/fail."""
        response = client.post("/speech/api/stt")
        assert response.status_code in (302, 303, 401)

    def test_stt_no_audio_file(self, auth_client):
        """POST /speech/api/stt without audio should return 400."""
        response = auth_client.post("/speech/api/stt")
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data


class TestTextToSpeech:
    """Test the TTS endpoint."""

    def test_tts_requires_auth(self, client):
        """POST /speech/api/tts without auth should redirect/fail."""
        response = client.post(
            "/speech/api/tts",
            data=json.dumps({"text": "Hello"}),
            content_type="application/json",
        )
        assert response.status_code in (302, 303, 401)

    def test_tts_empty_text(self, auth_client):
        """POST /speech/api/tts with empty text should return 400."""
        response = auth_client.post(
            "/speech/api/tts",
            data=json.dumps({"text": ""}),
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data
