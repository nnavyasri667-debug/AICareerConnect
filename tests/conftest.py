"""
tests/conftest.py — Shared Pytest Fixtures
=============================================
Provides reusable test fixtures: app instance,
test client, database session, and test user.
"""

import pytest
from app import create_app
from app.extensions import db as _db
from app.models.user import User


@pytest.fixture(scope="session")
def app():
    """Create a Flask app configured for testing."""
    app = create_app("testing")
    yield app


@pytest.fixture(scope="function")
def db(app):
    """Provide a clean database for each test."""
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.rollback()
        _db.drop_all()


@pytest.fixture
def client(app):
    """Provide a Flask test client."""
    return app.test_client()


@pytest.fixture
def test_user(db):
    """Create and return a test user."""
    user = User(username="testuser", email="test@example.com")
    user.set_password("password123")
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def auth_client(client, test_user):
    """Provide an authenticated test client."""
    client.post("/auth/login", data={
        "email": "test@example.com",
        "password": "password123",
    })
    return client
