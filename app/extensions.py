"""
app/extensions.py — Flask Extension Instances
===============================================
Centralizes all Flask extension instances in one place.
This prevents circular imports — extensions are created here
but initialized with the app in the factory (create_app).
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

# Database ORM
db = SQLAlchemy()

# Database migrations (Alembic wrapper)
migrate = Migrate()

# User session management
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"
