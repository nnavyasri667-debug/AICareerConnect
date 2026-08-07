"""
app/services/speech_service.py — Speech Services
===================================================
Handles Speech-to-Text (STT) and Text-to-Speech (TTS)
using multiple engine backends.

STT Engines: Google Speech Recognition, Whisper
TTS Engines: gTTS (Google), pyttsx3 (offline)
"""

import io
import logging
import tempfile
import os

logger = logging.getLogger(__name__)


class SpeechService:
    """Static service class for STT and TTS operations."""

    # ─── Speech-to-Text ──────────────────────────────────────────

    @staticmethod
    def transcribe(audio_file, engine="google"):
        """
        Transcribe an audio file to text.

        Args:
            audio_file: A file-like object (from Flask request.files).
            engine: STT engine to use — "google" or "whisper".

        Returns:
            Transcribed text string.
        """
        import speech_recognition as sr

        recognizer = sr.Recognizer()

        # Save uploaded file to a temporary location
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            audio_file.save(tmp)
            tmp_path = tmp.name

        try:
            with sr.AudioFile(tmp_path) as source:
                audio_data = recognizer.record(source)

            if engine == "google":
                text = recognizer.recognize_google(audio_data)
            elif engine == "whisper":
                text = recognizer.recognize_whisper(audio_data)
            else:
                raise ValueError(f"Unknown STT engine: {engine}")

            logger.info(f"Transcribed ({engine}): {text[:50]}...")
            return text

        finally:
            # Clean up temp file
            os.unlink(tmp_path)

    # ─── Text-to-Speech ──────────────────────────────────────────

    @staticmethod
    def synthesize(text, engine="gtts"):
        """
        Convert text to speech audio.

        Args:
            text: The text to synthesize.
            engine: TTS engine to use — "gtts" or "pyttsx3".

        Returns:
            Audio data as bytes (MP3 format).
        """
        if engine == "gtts":
            return SpeechService._synthesize_gtts(text)
        elif engine == "pyttsx3":
            return SpeechService._synthesize_pyttsx3(text)
        else:
            raise ValueError(f"Unknown TTS engine: {engine}")

    @staticmethod
    def _synthesize_gtts(text):
        """Synthesize speech using Google Text-to-Speech (online)."""
        from gtts import gTTS

        tts = gTTS(text=text, lang="en", slow=False)
        buffer = io.BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)

        logger.info(f"gTTS synthesized {len(text)} characters")
        return buffer.read()

    @staticmethod
    def _synthesize_pyttsx3(text):
        """Synthesize speech using pyttsx3 (offline)."""
        import pyttsx3

        engine = pyttsx3.init()

        # Save to a temporary file, then read bytes
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            engine.save_to_file(text, tmp_path)
            engine.runAndWait()

            with open(tmp_path, "rb") as f:
                audio_data = f.read()

            logger.info(f"pyttsx3 synthesized {len(text)} characters")
            return audio_data

        finally:
            os.unlink(tmp_path)
