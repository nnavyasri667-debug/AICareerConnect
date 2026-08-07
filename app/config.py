"""
app/config.py — Application Configuration
============================================
Defines configuration classes for different environments.
All sensitive values are loaded from environment variables.
"""

import os

basedir = os.path.abspath(os.path.dirname(__file__))


class BaseConfig:
    """Base configuration shared across all environments."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-fallback-secret-key")

    # SQLite database — stored in the instance/ folder
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(os.path.dirname(basedir), "instance", "aicareerconnect.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Mistral AI
    MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
    MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-large-latest")

    # Speech
    STT_ENGINE = os.getenv("STT_ENGINE", "google")
    TTS_ENGINE = os.getenv("TTS_ENGINE", "gtts")

    # Upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload


class DevelopmentConfig(BaseConfig):
    """Development-specific configuration."""

    DEBUG = True
    TESTING = False


class ProductionConfig(BaseConfig):
    """Production-specific configuration."""

    DEBUG = False
    TESTING = False
    # In production, SECRET_KEY MUST be set via environment variable
    SECRET_KEY = os.getenv("SECRET_KEY")


class TestingConfig(BaseConfig):
    """Testing-specific configuration."""

    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


# Map string keys to config classes
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
