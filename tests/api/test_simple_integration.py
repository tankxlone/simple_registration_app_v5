"""
Simple integration tests to verify basic setup
Tests basic authentication and API access
"""
import pytest
import json
from app.models import User


class TestSimpleIntegration:
    """Simple integration tests to verify setup"""
    
    def test_app_starts_and_health_check_works(self, client):
        """Test that the app starts and health endpoint works"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'status' in data
        assert data['status'] == 'healthy'
    
    def test_user_registration_creates_user(self, client, db_session):
        """Test that user registration creates a user in database"""
        # Register a user
        register_data = {
            'name': 'Simple Test User',
            'email': 'simple_test@example.com',
            'password': 'TestPass123!',
            'confirm_password': 'TestPass123!'
        }
        
        response = client.post('/auth/register',
                             data=json.dumps(register_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'Registration successful' in data['message']
        
        # Verify user was created in database
        user = User.query.filter_by(email='simple_test@example.com').first()
        assert user is not None
        assert user.name == 'Simple Test User'
        assert user.approval_status == 'pending'
    
    def test_login_with_cookies_works(self, client, db_session):
        """Test that login works and sets cookies properly"""
        # Create an approved user
        user = User(
            name='Cookie Test User',
            email='cookie_test@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login
        login_data = {
            'email': 'cookie_test@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'Login successful' in data['message']
        
        # Check that cookies were set (check for cookie names in Set-Cookie headers)
        set_cookies = response.headers.getlist('Set-Cookie')
        cookie_names = [cookie.split('=')[0] for cookie in set_cookies]
        assert 'access_token_cookie' in cookie_names
        assert 'refresh_token_cookie' in cookie_names
    
    def test_protected_route_with_cookies(self, client, db_session):
        """Test accessing protected route using cookies from login"""
        # Create an approved user
        user = User(
            name='Protected Test User',
            email='protected_test@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('TestPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login to get cookies
        login_data = {
            'email': 'protected_test@example.com',
            'password': 'TestPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Now try to access protected route with cookies
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'status' in data
