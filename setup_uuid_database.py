#!/usr/bin/env python3
"""
Database setup script for UUID-based models
This script will drop existing tables and recreate them with UUID support
"""
import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Feedback, TokenBlocklist, Notification, RecoveryCode, RecoveryAttempt

def setup_uuid_database():
    """Set up database with UUID support"""
    app = create_app()
    
    with app.app_context():
        print("🔄 Setting up database with UUID support...")
        
        # Drop all existing tables
        print("🗑️  Dropping existing tables...")
        db.drop_all()
        print("✅ Existing tables dropped!")
        
        # Create new tables with UUID support
        print("🏗️  Creating new tables with UUID support...")
        db.create_all()
        print("✅ New tables created successfully!")
        
        # Create admin user
        print("👤 Creating admin user...")
        admin = User(
            email='admin@example.com',
            name='Admin User',
            role='admin',
            approval_status='approved',  # Admin is auto-approved
            has_submitted_first_feedback=True  # Admin doesn't need first feedback
        )
        admin.set_password('AdminPass123!')
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created successfully!")
        print(f"   Email: {admin.email}")
        print(f"   Password: AdminPass123!")
        print(f"   ID: {admin.id}")
        print("   ⚠️  Please change the password after first login!")
        
        # Create sample users
        print("👥 Creating sample users...")
        user1 = User(
            email='user1@example.com',
            name='John Doe',
            role='user',
            approval_status='approved',  # Sample user is approved
            has_submitted_first_feedback=True  # Sample user has submitted feedback
        )
        user1.set_password('UserPass123!')
        
        user2 = User(
            email='user2@example.com',
            name='Jane Smith',
            role='user',
            approval_status='pending',  # Sample user is pending approval
            has_submitted_first_feedback=False  # Pending user hasn't submitted feedback
        )
        user2.set_password('UserPass123!')
        
        db.session.add(user1)
        db.session.add(user2)
        db.session.commit()
        print("✅ Sample users created successfully!")
        print(f"   User 1: {user1.email} (ID: {user1.id})")
        print(f"   User 2: {user2.email} (ID: {user2.id})")
        
        # Create sample feedback
        print("💬 Creating sample feedback...")
        feedback1 = Feedback(
            user_id=user1.id,
            text="This is a great product! I love how easy it is to use.",
            rating=5,
            sentiment_label='positive',
            sentiment_score=0.8
        )
        
        feedback2 = Feedback(
            user_id=user2.id,
            text="The product works well but could use some improvements.",
            rating=4,
            sentiment_label='positive',
            sentiment_score=0.6
        )
        
        db.session.add(feedback1)
        db.session.add(feedback2)
        db.session.commit()
        print("✅ Sample feedback created successfully!")
        print(f"   Feedback 1: ID {feedback1.id}")
        print(f"   Feedback 2: ID {feedback2.id}")
        
        print("\n🎉 UUID Database setup completed successfully!")
        print("\nYou can now:")
        print("1. Run the Flask app: python -m flask run")
        print("2. Login as admin: admin@example.com / AdminPass123!")
        print("3. Login as user: user1@example.com / UserPass123!")
        print("\nNote: All IDs are now UUIDs instead of integers!")

if __name__ == '__main__':
    setup_uuid_database()
