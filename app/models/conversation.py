"""
app/models/conversation.py — Conversation Model
===================================================
Stores the full chat history between users and the
Mistral AI assistant for context persistence and analytics.
"""

from datetime import datetime, timezone
from app.extensions import db


class Conversation(db.Model):
    """A single exchange (prompt + response) in an AI chat session."""

    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    session_id = db.Column(db.String(36), nullable=False, index=True)  # Groups a chat session
    role = db.Column(db.String(20), nullable=False)  # "user" or "assistant"
    content = db.Column(db.Text, nullable=False)
    input_method = db.Column(db.String(20), default="text")  # "text" or "speech"
    tokens_used = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        """Serialize to dictionary for JSON responses."""
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "input_method": self.input_method,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<Conversation {self.id} ({self.role})>"
