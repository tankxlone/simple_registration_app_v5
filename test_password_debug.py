#!/usr/bin/env python3
"""
Debug script to test password and login process
"""
from app import create_app, db
from app.models import User
from config import TestingConfig

def test_password():
    app = create_app(TestingConfig)
    with app.app_context():
        # Check if user exists
        user = User.query.filter_by(email='user@testing.com').first()
        print(f"User found: {user is not None}")
        
        if user:
            print(f"Email: {user.email}")
            print(f"Password hash: {user.password_hash[:50]}...")
            
            # Test different passwords
            test_passwords = [
                'UserPass123!',
                'userpass123!',
                'UserPass123',
                'UserPass123!!',
                'AdminPass123!'
            ]
            
            for password in test_passwords:
                result = user.check_password(password)
                print(f"Password '{password}': {result}")
            
            # Try to recreate the user with the same password
            print("\n--- Testing password recreation ---")
            test_user = User(email='test@example.com', name='Test')
            test_user.set_password('UserPass123!')
            print(f"New user password check: {test_user.check_password('UserPass123!')}")
            
            # Compare password hashes
            print(f"Original hash: {user.password_hash[:50]}...")
            print(f"New hash: {test_user.password_hash[:50]}...")
            print(f"Hashes match: {user.password_hash == test_user.password_hash}")

if __name__ == '__main__':
    test_password()
