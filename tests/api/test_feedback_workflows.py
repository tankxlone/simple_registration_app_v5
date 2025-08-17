"""
Integration tests for feedback submission workflows
Tests complete feedback journeys: submission → notification → admin access
"""
import pytest
import json
from app.models import User, Feedback, Notification


class TestFeedbackWorkflows:
    """Test complete feedback submission workflows"""
    
    def test_feedback_submission_workflow(self, client, db_session):
        """Test complete workflow: login → submit feedback → verify notification"""
        # Create approved user
        user = User(
            name='Feedback User',
            email='feedback_workflow@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login user
        login_data = {
            'email': 'feedback_workflow@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'Login successful' in data['message']
        
        # Submit feedback
        feedback_data = {
            'text': 'This is a great application! I really enjoy using it.',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(feedback_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'Feedback submitted successfully' in data['message']
        
        # Verify feedback was stored in database
        feedback = Feedback.query.filter_by(user_id=user.id).first()
        assert feedback is not None
        assert feedback.text == 'This is a great application! I really enjoy using it.'
        assert feedback.rating == 5
        assert feedback.sentiment_label in ['positive', 'negative', 'neutral']
        assert feedback.sentiment_score is not None
        
        # Verify notification was created for admin
        notification = Notification.query.filter_by(
            user_id=user.id,
            type='feedback'
        ).first()
        assert notification is not None
        assert notification.recipient_role == 'admin'
        assert 'feedback' in notification.message.lower()
        
        # Verify user's feedback status was updated
        user = User.query.get(user.id)
        assert user.has_submitted_feedback is True
        assert user.has_submitted_first_feedback is True
    
    def test_first_feedback_special_notification(self, client, db_session):
        """Test that first feedback creates special notification"""
        # Create approved user (no feedback submitted yet)
        user = User(
            name='First Feedback User',
            email='first_feedback_workflow@example.com',
            role='user',
            approval_status='approved',
            has_submitted_feedback=False,
            has_submitted_first_feedback=False
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login user
        login_data = {
            'email': 'first_feedback_workflow@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Submit first feedback
        feedback_data = {
            'text': 'My first feedback submission!',
            'rating': 4
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(feedback_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        
        # Verify first feedback notification was created
        first_feedback_notification = Notification.query.filter_by(
            user_id=user.id,
            type='first_feedback'
        ).first()
        assert first_feedback_notification is not None
        assert 'first' in first_feedback_notification.message.lower()
        
        # Verify regular feedback notification was also created
        regular_notification = Notification.query.filter_by(
            user_id=user.id,
            type='feedback'
        ).first()
        assert regular_notification is not None
    
    def test_feedback_validation_workflow(self, client, db_session):
        """Test feedback validation in submission workflow"""
        # Create approved user
        user = User(
            name='Validation User',
            email='validation_workflow@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login user
        login_data = {
            'email': 'validation_workflow@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Test empty feedback text
        empty_feedback = {
            'text': '',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(empty_feedback),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Feedback text is required' in data['message']
        
        # Test short feedback text
        short_feedback = {
            'text': 'Too short',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(short_feedback),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Feedback text must be between 10 and 500 characters' in data['message']
        
        # Test invalid rating
        invalid_rating_feedback = {
            'text': 'This is a valid feedback text that meets the minimum length requirement.',
            'rating': 0
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(invalid_rating_feedback),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Rating must be between 1 and 5' in data['message']
    
    def test_feedback_without_authentication(self, client):
        """Test feedback submission without authentication"""
        feedback_data = {
            'text': 'This should fail without authentication',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(feedback_data),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Missing token' in data['message']
    
    def test_multiple_feedback_submissions(self, client, db_session):
        """Test multiple feedback submissions from same user"""
        # Create approved user
        user = User(
            name='Multiple Feedback User',
            email='multiple_feedback@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login user
        login_data = {
            'email': 'multiple_feedback@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Submit first feedback
        feedback1_data = {
            'text': 'First feedback submission',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(feedback1_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        
        # Submit second feedback
        feedback2_data = {
            'text': 'Second feedback submission',
            'rating': 4
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(feedback2_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        
        # Verify both feedbacks were stored
        feedbacks = Feedback.query.filter_by(user_id=user.id).all()
        assert len(feedbacks) == 2
        
        # Verify only one first_feedback notification (for first submission)
        first_feedback_notifications = Notification.query.filter_by(
            user_id=user.id,
            type='first_feedback'
        ).all()
        assert len(first_feedback_notifications) == 1
        
        # Verify multiple feedback notifications
        feedback_notifications = Notification.query.filter_by(
            user_id=user.id,
            type='feedback'
        ).all()
        assert len(feedback_notifications) == 2
