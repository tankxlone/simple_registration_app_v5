#!/usr/bin/env python3
"""
Debug script to test login functionality
"""
from app import create_app, db
from app.models import User
from config import TestingConfig

def test_login():
    app = create_app(TestingConfig)
    with app.app_context():
        # Check if user exists
        user = User.query.filter_by(email='user@testing.com').first()
        print(f"User found: {user is not None}")
        
        if user:
            print(f"Email: {user.email}")
            print(f"Password check: {user.check_password('UserPass123!')}")
            print(f"Is active: {user.is_active}")
            print(f"Approval status: {user.approval_status}")
            print(f"Role: {user.role}")
            
            # Test the approval methods
            print(f"Is pending: {user.is_pending()}")
            print(f"Is approved: {user.is_approved()}")
            print(f"Is rejected: {user.is_rejected()}")
        else:
            print("User not found!")

if __name__ == '__main__':
    test_login()
