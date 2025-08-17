#!/usr/bin/env python3
"""
Testing Database Initialization Script
Initializes the testing database with proper schema and sample data.
"""

import os
import sys
from datetime import datetime, UTC
from sqlalchemy import inspect

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Feedback, Notification, RecoveryCode, RecoveryAttempt
from config import TestingConfig

def init_testing_database():
    """Initialize the testing database with schema and sample data"""
    
    print("🧪 Initializing Testing Database...")
    print(f"📊 Database: {TestingConfig.SQLALCHEMY_DATABASE_URI}")
    
    # Create Flask app with testing config
    app = create_app(TestingConfig)
    
    with app.app_context():
        try:
            # Drop all tables (clean slate for testing)
            print("🗑️  Dropping existing tables...")
            db.drop_all()
            
            # Create all tables
            print("🏗️  Creating database tables...")
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Create admin user for testing
            print("👤 Creating admin user...")
            admin = User(
                email='admin@testing.com',
                name='Admin User',
                role='admin',
                approval_status='approved',
                is_active=True
            )
            admin.set_password('AdminPass123!')
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully!")
            print(f"   Email: {admin.email}")
            print(f"   Password: AdminPass123!")
            
            # Create a test user for E2E testing
            print("👤 Creating test user...")
            test_user = User(
                email='user@testing.com',
                name='Test User',
                role='user',
                approval_status='approved',
                is_active=True
            )
            test_user.set_password('UserPass123!')
            db.session.add(test_user)
            db.session.commit()
            print("✅ Test user created successfully!")
            print(f"   Email: {test_user.email}")
            print(f"   Password: UserPass123!")
            
            # Create sample notifications
            print("🔔 Creating sample notifications...")
            notifications = [
                Notification(
                    type='registration',
                    message=f'New user registration: {test_user.name}',
                    user_id=test_user.id,
                    read=False
                ),
                Notification(
                    type='feedback',
                    message='New feedback submitted',
                    user_id=test_user.id,
                    read=False
                )
            ]
            for notification in notifications:
                db.session.add(notification)
            db.session.commit()
            print("✅ Sample notifications created successfully!")
            
            # Verify database schema
            print("\n🔍 Verifying database schema...")
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            expected_tables = ['users', 'feedback', 'notifications', 'token_blocklist', 'recovery_codes', 'recovery_attempts']
            for table in expected_tables:
                if table in tables:
                    print(f"   ✅ {table} table exists")
                else:
                    print(f"   ❌ {table} table missing")
            
            # Database statistics
            print("\n📊 Database Statistics:")
            print(f"   Users: {User.query.count()}")
            print(f"   Feedback: {Feedback.query.count()}")
            print(f"   Notifications: {Notification.query.count()}")
            print(f"   Recovery Codes: {RecoveryCode.query.count()}")
            print(f"   Recovery Attempts: {RecoveryAttempt.query.count()}")
            
            print("\n🎉 Testing database initialization completed!")
            print("\nYou can now:")
            print("1. Run E2E tests: python run_e2e_tests.py")
            print("2. Login as admin: admin@testing.com / AdminPass123!")
            print("3. Login as user: user@testing.com / UserPass123!")
            
        except Exception as e:
            print(f"❌ Error initializing testing database: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    init_testing_database()
