"""
app/__init__.py — Application Factory
=======================================
Uses the Factory Pattern to create and configure the Flask application.
This avoids circular imports and makes testing easier by allowing
multiple app instances with different configurations.
"""

import os
from flask import Flask
from dotenv import load_dotenv

from app.config import config_map
from app.extensions import db, migrate, login_manager


def create_app(config_name=None):
    """
    Create and configure the Flask application.

    Args:
        config_name: Configuration key ('development', 'production', 'testing').
                     Defaults to FLASK_ENV environment variable or 'development'.

    Returns:
        Configured Flask application instance.
    """
    # Load environment variables from .env file
    load_dotenv()

    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_map[config_name])

    # Ensure the instance folder exists (SQLite DB lives here)
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize Flask extensions
    _register_extensions(app)

    # Register Blueprints
    _register_blueprints(app)

    # Register error handlers
    _register_error_handlers(app)

    return app


def _register_extensions(app):
    """Bind Flask extensions to the app instance."""
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Create tables if they don't exist (dev convenience)
    with app.app_context():
        from app import models  # noqa: F401 — triggers model registration
        db.create_all()


def _register_blueprints(app):
    """Register all route Blueprints with the app."""
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.ai_chat import ai_chat_bp
    from app.routes.speech import speech_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(ai_chat_bp)
    app.register_blueprint(speech_bp)


def _register_error_handlers(app):
    """Register custom error pages."""

    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Resource not found"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {"error": "Internal server error"}, 500
