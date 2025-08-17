#!/usr/bin/env python3
"""
Simple database initialization script
Run this to set up your database and create an admin user
"""
import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Feedback, TokenBlocklist, Notification, RecoveryCode, RecoveryAttempt

def init_database():
    """Initialize the database"""
    app = create_app()
    
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            print("Creating admin user...")
            admin = User(
                email='admin@example.com',
                name='Admin User',
                role='admin',
                approval_status='approved'  # Admin should be approved by default
            )
            admin.set_password('AdminPass123!')
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully!")
            print(f"   Email: {admin.email}")
            print(f"   Password: AdminPass123!")
            print("   ⚠️  Please change the password after first login!")
        else:
            print(f"✅ Admin user already exists: {admin.email}")
        
        # Create sample data if no feedback exists
        if Feedback.query.count() == 0:
            print("Creating sample data...")
            
            # Create sample users
            user1 = User(
                email='user1@example.com',
                name='John Doe',
                role='user',
                approval_status='approved'  # Sample users approved for testing
            )
            user1.set_password('UserPass123!')
            
            user2 = User(
                email='user2@example.com',
                name='Jane Smith',
                role='user',
                approval_status='approved'  # Sample users approved for testing
            )
            user2.set_password('UserPass123!')
            
            db.session.add(user1)
            db.session.add(user2)
            db.session.commit()
            
            # Create sample feedback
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
            
            # Create sample notifications
            notification1 = Notification(
                message="New user registration: John Doe (user1@example.com)",
                type="registration",
                user_id=user1.id,
                recipient_role="admin",
                event_data={"user_id": user1.id, "email": user1.email}
            )
            
            notification2 = Notification(
                message="New user registration: Jane Smith (user2@example.com)",
                type="registration",
                user_id=user2.id,
                recipient_role="admin",
                event_data={"user_id": user2.id, "email": user2.email}
            )
            
            notification3 = Notification(
                message="New feedback submitted by John Doe",
                type="feedback",
                user_id=user1.id,
                recipient_role="admin",
                event_data={"user_id": user1.id, "rating": 5}
            )
            
            db.session.add(notification1)
            db.session.add(notification2)
            db.session.add(notification3)
            db.session.commit()
            
            print("✅ Sample data created successfully!")
        else:
            print(f"✅ Sample data already exists ({Feedback.query.count()} feedback entries)")
        
        # Verify all tables were created
        print("\n🔍 Verifying database schema...")
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        expected_tables = ['users', 'feedback', 'token_blocklist', 'notifications', 'recovery_codes', 'recovery_attempts']
        
        for table in expected_tables:
            if table in tables:
                print(f"   ✅ {table} table exists")
            else:
                print(f"   ❌ {table} table missing!")
        
        print(f"\n📊 Database Statistics:")
        print(f"   Users: {User.query.count()}")
        print(f"   Feedback: {Feedback.query.count()}")
        print(f"   Notifications: {Notification.query.count()}")
        print(f"   Recovery Codes: {RecoveryCode.query.count()}")
        print(f"   Recovery Attempts: {RecoveryAttempt.query.count()}")
        
        print("\n🎉 Database initialization completed!")
        print("\nYou can now:")
        print("1. Run the Flask app: python -m flask run")
        print("2. Login as admin: admin@example.com / AdminPass123!")
        print("3. Login as user: user1@example.com / UserPass123!")
        print("4. Check notifications in admin panel")

if __name__ == '__main__':
    init_database()
