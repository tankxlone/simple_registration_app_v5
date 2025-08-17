"""
Pytest configuration and fixtures for Flask application testing
"""
import pytest
import os
import tempfile
from app import create_app, db
from app.models import User, Feedback, Notification


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary file to isolate the database for each test
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False,  # Disable CSRF for testing
        'SECRET_KEY': 'test-secret-key'
    })

    # Create the database and load test data
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def db_session(app):
    """Database session for testing."""
    with app.app_context():
        yield db.session


@pytest.fixture
def sample_user(db_session):
    """Create a sample user for testing."""
    user = User(
        name='Test User',
        email='test@example.com',
        role='user',
        approval_status='approved'
    )
    user.set_password('TestPass123!')
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def sample_admin(db_session):
    """Create a sample admin user for testing."""
    admin = User(
        name='Admin User',
        email='admin@example.com',
        role='admin',
        approval_status='approved'
    )
    admin.set_password('AdminPass123!')
    db_session.add(admin)
    db_session.commit()
    return admin


@pytest.fixture
def sample_feedback(db_session, sample_user):
    """Create a sample feedback for testing."""
    feedback = Feedback(
        user_id=sample_user.id,
        text='This is a test feedback message.',
        rating=5,
        sentiment_label='positive',
        sentiment_score=0.8
    )
    db_session.add(feedback)
    db_session.commit()
    return feedback


@pytest.fixture
def sample_notification(db_session, sample_user):
    """Create a sample notification for testing."""
    notification = Notification(
        message='Test notification message',
        type='registration',
        user_id=sample_user.id,
        recipient_role='admin'
    )
    db_session.add(notification)
    db_session.commit()
    return notification
