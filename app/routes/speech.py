"""
app/routes/speech.py — Speech Routes
=======================================
Exposes endpoints for Speech-to-Text (STT) and
Text-to-Speech (TTS) functionality.
"""

import io
from flask import Blueprint, request, jsonify, send_file, current_app
from flask_login import login_required

from app.services.speech_service import SpeechService

speech_bp = Blueprint("speech", __name__, url_prefix="/speech")


@speech_bp.route("/api/stt", methods=["POST"])
@login_required
def speech_to_text():
    """
    Convert uploaded audio to text.

    Expects: multipart/form-data with an 'audio' file field.
    Returns: JSON with the transcribed text.
    """
    if "audio" not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files["audio"]

    if audio_file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    try:
        engine = current_app.config.get("STT_ENGINE", "google")
        text = SpeechService.transcribe(audio_file, engine=engine)
        return jsonify({"text": text, "engine": engine})
    except Exception as e:
        return jsonify({"error": f"Transcription failed: {str(e)}"}), 500


@speech_bp.route("/api/tts", methods=["POST"])
@login_required
def text_to_speech():
    """
    Convert text to speech audio.

    Expects: JSON with a 'text' field.
    Returns: Audio file (MP3).
    """
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "Text cannot be empty"}), 400

    try:
        engine = current_app.config.get("TTS_ENGINE", "gtts")
        audio_buffer = SpeechService.synthesize(text, engine=engine)

        return send_file(
            io.BytesIO(audio_buffer),
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="response.mp3",
        )
    except Exception as e:
        return jsonify({"error": f"Speech synthesis failed: {str(e)}"}), 500
