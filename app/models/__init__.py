"""
app/models/__init__.py — Model Package Initializer
=====================================================
Imports all models so SQLAlchemy discovers them when
db.create_all() or Flask-Migrate runs.
"""

from app.models.user import User  # noqa: F401
from app.models.career import CareerProfile, Skill  # noqa: F401
from app.models.conversation import Conversation  # noqa: F401
