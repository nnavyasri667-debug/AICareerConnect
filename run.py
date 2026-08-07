"""
run.py — Application Entry Point
=================================
This is the single entry point to start the AI Career Connect server.
It imports the app factory and runs the Flask development server.

Usage:
    python run.py
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
