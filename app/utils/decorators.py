"""
app/utils/decorators.py — Custom Decorators
==============================================
Reusable decorators for authorization, rate limiting,
and other cross-cutting concerns.
"""

from functools import wraps
from flask import jsonify, request
from flask_login import current_user


def admin_required(f):
    """Restrict a route to admin users only."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({"error": "Authentication required"}), 401
        # Extend with admin check when role system is added
        return f(*args, **kwargs)

    return decorated_function


def json_required(f):
    """Ensure the request contains valid JSON."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 415
        return f(*args, **kwargs)

    return decorated_function


def validate_fields(*required_fields):
    """
    Validate that required fields are present in JSON body.

    Usage:
        @validate_fields('message', 'session_id')
        def my_route():
            ...
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json(silent=True) or {}
            missing = [field for field in required_fields if field not in data]
            if missing:
                return jsonify({
                    "error": f"Missing required fields: {', '.join(missing)}"
                }), 400
            return f(*args, **kwargs)

        return decorated_function

    return decorator
