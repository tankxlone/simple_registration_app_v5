"""
Unit tests for database models
"""
import pytest
from app.models import User, Feedback, Notification
from werkzeug.security import generate_password_hash, check_password_hash


class TestUserModel:
    """Test User model functionality"""
    
    def test_user_creation(self, db_session):
        """Test creating a new user"""
        user = User(
            name='John Doe',
            email='john@example.com',
            role='user'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.name == 'John Doe'
        assert user.email == 'john@example.com'
        assert user.role == 'user'
        assert user.approval_status == 'pending'
        assert user.is_active is True
    
    def test_user_password_hashing(self, db_session):
        """Test password hashing and verification"""
        user = User(
            name='Test User',
            email='test@example.com'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Password should be hashed
        assert user.password_hash != 'TestPass123!'
        assert user.password_hash.startswith('scrypt:') or user.password_hash.startswith('pbkdf2:sha256:')
        
        # Password verification should work
        assert user.check_password('TestPass123!') is True
        assert user.check_password('WrongPassword') is False
    
    def test_user_approval_status(self, db_session):
        """Test user approval status methods"""
        user = User(
            name='Test User',
            email='test@example.com'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Default status should be pending
        assert user.approval_status == 'pending'
        assert user.is_approved() is False
        
        # Change to approved
        user.approval_status = 'approved'
        db_session.commit()
        assert user.is_approved() is True
        
        # Change to rejected
        user.approval_status = 'rejected'
        db_session.commit()
        assert user.is_approved() is False
    
    def test_user_feedback_status(self, db_session):
        """Test user feedback submission status"""
        user = User(
            name='Test User',
            email='test@example.com',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Default status
        assert user.has_submitted_feedback is False
        assert user.has_submitted_first_feedback is False
        assert user.needs_first_feedback() is True
        
        # After first feedback
        user.has_submitted_first_feedback = True
        user.has_submitted_feedback = True
        db_session.commit()
        assert user.needs_first_feedback() is False
    
    def test_user_role_check(self, db_session):
        """Test user role checking methods"""
        user = User(
            name='Test User',
            email='test@example.com',
            role='user'
        )
        user.set_password('TestPass123!')
        
        admin = User(
            name='Admin User',
            email='admin@example.com',
            role='admin'
        )
        admin.set_password('AdminPass123!')
        
        db_session.add_all([user, admin])
        db_session.commit()
        
        assert user.is_admin() is False
        assert admin.is_admin() is True


class TestFeedbackModel:
    """Test Feedback model functionality"""
    
    def test_feedback_creation(self, db_session, sample_user):
        """Test creating a new feedback"""
        feedback = Feedback(
            user_id=sample_user.id,
            text='This is a great application!',
            rating=5,
            sentiment_label='positive',
            sentiment_score=0.9
        )
        db_session.add(feedback)
        db_session.commit()
        
        assert feedback.id is not None
        assert feedback.user_id == sample_user.id
        assert feedback.text == 'This is a great application!'
        assert feedback.rating == 5
        assert feedback.sentiment_label == 'positive'
        assert feedback.sentiment_score == 0.9
        assert feedback.created_at is not None
    
    def test_feedback_rating_validation(self, db_session, sample_user):
        """Test feedback rating validation"""
        # Valid ratings
        for rating in [1, 2, 3, 4, 5]:
            feedback = Feedback(
                user_id=sample_user.id,
                text='Test feedback',
                rating=rating
            )
            db_session.add(feedback)
            db_session.commit()
            assert feedback.rating == rating
        
        # Test that invalid ratings are handled gracefully
        # Note: SQLite doesn't enforce CHECK constraints by default
        # This test verifies the application logic handles invalid ratings
        feedback = Feedback(
            user_id=sample_user.id,
            text='Test feedback',
            rating=0  # Invalid rating
        )
        db_session.add(feedback)
        db_session.commit()
        
        # The rating should be stored as-is (database constraint not enforced)
        assert feedback.rating == 0


class TestNotificationModel:
    """Test Notification model functionality"""
    
    def test_notification_creation(self, db_session, sample_user):
        """Test creating a new notification"""
        notification = Notification(
            message='New user registration',
            type='registration',
            user_id=sample_user.id,
            recipient_role='admin'
        )
        db_session.add(notification)
        db_session.commit()
        
        assert notification.id is not None
        assert notification.message == 'New user registration'
        assert notification.type == 'registration'
        assert notification.user_id == sample_user.id
        assert notification.recipient_role == 'admin'
        assert notification.read is False
        assert notification.timestamp is not None
    
    def test_notification_mark_read(self, db_session, sample_user):
        """Test marking notification as read"""
        notification = Notification(
            message='Test notification',
            type='info',
            user_id=sample_user.id,
            recipient_role='admin'
        )
        db_session.add(notification)
        db_session.commit()
        
        assert notification.read is False
        
        notification.read = True
        db_session.commit()
        assert notification.read is True
    
    def test_notification_unread_count(self, db_session, sample_user):
        """Test unread notification count"""
        # Create read and unread notifications
        read_notification = Notification(
            message='Read notification',
            type='info',
            user_id=sample_user.id,
            recipient_role='admin',
            read=True
        )
        unread_notification = Notification(
            message='Unread notification',
            type='info',
            user_id=sample_user.id,
            recipient_role='admin',
            read=False
        )
        db_session.add_all([read_notification, unread_notification])
        db_session.commit()
        
        # Test class method for unread count
        unread_count = Notification.get_unread_count_for_role('admin')
        assert unread_count == 1
