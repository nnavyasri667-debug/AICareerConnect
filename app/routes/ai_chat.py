"""
app/routes/ai_chat.py — AI Chat Routes
==========================================
Handles the Mistral AI chat interface — sending messages,
retrieving conversation history, and managing sessions.
"""

import uuid
from flask import Blueprint, render_template, request, jsonify, session
from flask_login import login_required, current_user

from app.extensions import db
from app.models.conversation import Conversation
from app.services.mistral_service import MistralService

ai_chat_bp = Blueprint("ai_chat", __name__, url_prefix="/chat")


@ai_chat_bp.route("/")
@login_required
def index():
    """Render the AI chat interface."""
    # Create or retrieve session ID for this chat session
    if "chat_session_id" not in session:
        session["chat_session_id"] = str(uuid.uuid4())

    history = Conversation.query.filter_by(
        user_id=current_user.id, session_id=session["chat_session_id"]
    ).order_by(Conversation.created_at.asc()).all()

    return render_template("chat/index.html", history=history)


@ai_chat_bp.route("/api/send", methods=["POST"])
@login_required
def send_message():
    """Send a user message to Mistral AI and return the response."""
    data = request.get_json()
    user_message = data.get("message", "").strip()
    input_method = data.get("input_method", "text")  # "text" or "speech"

    if not user_message:
        return jsonify({"error": "Message cannot be empty"}), 400

    session_id = session.get("chat_session_id", str(uuid.uuid4()))

    # Save user message to database
    user_entry = Conversation(
        user_id=current_user.id,
        session_id=session_id,
        role="user",
        content=user_message,
        input_method=input_method,
    )
    db.session.add(user_entry)

    # Build conversation context from history
    history = Conversation.query.filter_by(
        user_id=current_user.id, session_id=session_id
    ).order_by(Conversation.created_at.asc()).all()

    messages = [{"role": msg.role, "content": msg.content} for msg in history]
    messages.append({"role": "user", "content": user_message})

    # Call Mistral AI
    try:
        ai_response, tokens = MistralService.chat(messages)
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"AI service error: {str(e)}"}), 500

    # Save AI response to database
    ai_entry = Conversation(
        user_id=current_user.id,
        session_id=session_id,
        role="assistant",
        content=ai_response,
        tokens_used=tokens,
    )
    db.session.add(ai_entry)
    db.session.commit()

    return jsonify({
        "response": ai_response,
        "tokens_used": tokens,
        "message_id": ai_entry.id,
    })


@ai_chat_bp.route("/api/history")
@login_required
def get_history():
    """Return the current session's conversation history."""
    session_id = session.get("chat_session_id")
    if not session_id:
        return jsonify([])

    history = Conversation.query.filter_by(
        user_id=current_user.id, session_id=session_id
    ).order_by(Conversation.created_at.asc()).all()

    return jsonify([msg.to_dict() for msg in history])


@ai_chat_bp.route("/api/new-session", methods=["POST"])
@login_required
def new_session():
    """Start a new chat session."""
    session["chat_session_id"] = str(uuid.uuid4())
    return jsonify({"session_id": session["chat_session_id"]})
