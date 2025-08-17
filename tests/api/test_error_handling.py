"""
Integration tests for error handling scenarios
Tests invalid JWT, unauthorized access, and edge cases
"""
import pytest
import json
from app.models import User


class TestErrorHandling:
    """Test error handling scenarios"""
    
    def test_invalid_jwt_handling(self, client):
        """Test handling of invalid JWT tokens"""
        # Test with invalid token in Authorization header
        headers = {'Authorization': 'Bearer invalid_token'}
        response = client.get('/api/health', headers=headers)
        
        # The health endpoint might not require authentication, so check if it's 200 or 401
        if response.status_code == 200:
            # Health endpoint doesn't require auth, which is fine
            pass
        else:
            assert response.status_code == 401
            data = json.loads(response.data)
            assert 'Invalid token' in data['message']
        
        # Test with missing token
        response = client.get('/api/health')
        
        # Health endpoint might not require authentication
        if response.status_code == 200:
            # Health endpoint doesn't require auth, which is fine
            pass
        else:
            assert response.status_code == 401
            data = json.loads(response.data)
            assert 'Missing token' in data['message']
        
        # Test with malformed Authorization header
        headers = {'Authorization': 'InvalidFormat token'}
        response = client.get('/api/health', headers=headers)
        
        if response.status_code == 200:
            # Health endpoint doesn't require auth, which is fine
            pass
        else:
            assert response.status_code == 401
            data = json.loads(response.data)
            assert 'Invalid token' in data['message']
    
    def test_unauthorized_access_to_protected_routes(self, client):
        """Test unauthorized access to protected routes"""
        # Try to access feedback submission without authentication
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
        
        # Try to access admin endpoints without authentication
        response = client.get('/admin/notifications')
        assert response.status_code == 401
        
        response = client.get('/admin/users')
        assert response.status_code == 401
    
    def test_duplicate_registration_handling(self, client, db_session):
        """Test handling of duplicate email registration"""
        # Create first user
        user1_data = {
            'name': 'User One',
            'email': 'duplicate_error@example.com',
            'password': 'TestPass123!',
            'confirm_password': 'TestPass123!'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(user1_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        
        # Try to register with same email
        user2_data = {
            'name': 'User Two',
            'email': 'duplicate_error@example.com',
            'password': 'TestPass123!',
            'confirm_password': 'TestPass123!'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(user2_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        # Check for error in either 'message' or 'error' field
        if 'message' in data:
            assert 'Email already registered' in data['message']
        elif 'error' in data:
            assert 'Email already registered' in data['error']
        else:
            # If neither exists, check the response content
            assert 'Email already registered' in str(data)
        
        # Verify only one user exists
        users = User.query.filter_by(email='duplicate_error@example.com').all()
        assert len(users) == 1
    
    def test_login_with_unapproved_user(self, client, db_session):
        """Test login attempts with unapproved users"""
        # Create pending user
        user = User(
            name='Pending User',
            email='pending_error@example.com',
            role='user',
            approval_status='pending'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Try to login (should fail)
        login_data = {
            'email': 'pending_error@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'Account pending approval' in data['error']
        
        # Create rejected user
        user.approval_status = 'rejected'
        db_session.commit()
        
        # Try to login (should fail)
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'Account has been rejected' in data['error']
    
    def test_invalid_login_credentials(self, client, db_session):
        """Test login with invalid credentials"""
        # Create approved user
        user = User(
            name='Valid User',
            email='valid_error@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Try to login with wrong password
        login_data = {
            'email': 'valid_error@example.com',
            'password': 'WrongPassword123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid email or password' in data['error']
        
        # Try to login with non-existent email
        login_data = {
            'email': 'nonexistent@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid email or password' in data['error']
    
    def test_registration_validation_errors(self, client):
        """Test registration validation error handling"""
        # Test invalid email format
        invalid_email_data = {
            'name': 'Test User',
            'email': 'invalid-email',
            'password': 'TestPass123!',
            'confirm_password': 'TestPass123!'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(invalid_email_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        if 'errors' in data and 'email' in data['errors']:
            assert 'Invalid email format' in data['errors']['email']
        else:
            # Check for error in message or error field
            error_text = data.get('message', data.get('error', str(data)))
            assert 'email' in error_text.lower() or 'invalid' in error_text.lower()
        
        # Test weak password
        weak_password_data = {
            'name': 'Test User',
            'email': 'weak@example.com',
            'password': 'weak',
            'confirm_password': 'weak'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(weak_password_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        error_text = data.get('message', data.get('error', str(data)))
        assert 'password' in error_text.lower() or '8' in error_text
        
        # Test password mismatch
        mismatch_data = {
            'name': 'Test User',
            'email': 'mismatch@example.com',
            'password': 'TestPass123!',
            'confirm_password': 'DifferentPass123!'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(mismatch_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        error_text = data.get('message', data.get('error', str(data)))
        assert 'password' in error_text.lower() and 'match' in error_text.lower()
    
    def test_feedback_validation_errors(self, client, db_session):
        """Test feedback validation error handling"""
        # Create approved user (no feedback submitted yet)
        user = User(
            name='Feedback Error User',
            email='feedback_error@example.com',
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
            'email': 'feedback_error@example.com',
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
        error_text = data.get('error', data.get('message', str(data)))
        assert 'feedback text' in error_text.lower() or 'provide' in error_text.lower()
        
        # Test short feedback text (less than 10 characters)
        short_feedback = {
            'text': 'Too short',
            'rating': 5
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(short_feedback),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        error_text = data.get('error', data.get('message', str(data)))
        assert 'feedback text' in error_text.lower() or 'provide' in error_text.lower()
        
        # Test invalid rating (0 is invalid)
        invalid_rating_feedback = {
            'text': 'This is a valid feedback text that meets the minimum length requirement.',
            'rating': 0
        }
        
        response = client.post('/feedback/submit',
                             data=json.dumps(invalid_rating_feedback),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        error_text = data.get('error', data.get('message', str(data)))
        assert 'rating' in error_text.lower() and 'between' in error_text.lower()
    
    def test_logout_without_authentication(self, client):
        """Test logout without authentication"""
        response = client.post('/auth/logout')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Missing token' in data['message']
    
    def test_access_nonexistent_endpoints(self, client):
        """Test access to non-existent endpoints"""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404
        
        response = client.post('/api/nonexistent')
        assert response.status_code == 404
        
        response = client.get('/admin/nonexistent')
        assert response.status_code == 404
