"""
app/utils/helpers.py — Helper Functions
==========================================
General-purpose utility functions used across
the application — formatting, validation, etc.
"""

import re
from datetime import datetime, timezone


def format_timestamp(dt):
    """Format a datetime object for display."""
    if dt is None:
        return "N/A"
    return dt.strftime("%b %d, %Y at %I:%M %p")


def time_ago(dt):
    """Return a human-readable 'time ago' string."""
    if dt is None:
        return "never"

    now = datetime.now(timezone.utc)
    diff = now - dt

    seconds = diff.total_seconds()
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    else:
        days = int(seconds // 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"


def sanitize_input(text):
    """Remove potentially dangerous characters from user input."""
    if not text:
        return ""
    # Strip HTML tags
    clean = re.sub(r"<[^>]+>", "", text)
    # Strip excessive whitespace
    clean = " ".join(clean.split())
    return clean.strip()


def truncate_text(text, max_length=100):
    """Truncate text with ellipsis if it exceeds max_length."""
    if not text or len(text) <= max_length:
        return text
    return text[:max_length].rsplit(" ", 1)[0] + "..."


def validate_email(email):
    """Basic email format validation."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))
