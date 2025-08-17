#!/usr/bin/env python3
"""
Script to fix admin approval status for existing databases
"""
from app import create_app, db
from app.models import User

def fix_admin_approval():
    """Fix admin user approval status"""
    app = create_app()
    
    with app.app_context():
        # Find admin user
        admin = User.query.filter_by(role='admin').first()
        
        if not admin:
            print("❌ No admin user found!")
            return
        
        print(f"Found admin user: {admin.email}")
        print(f"Current approval status: {admin.approval_status}")
        
        if admin.approval_status == 'pending':
            # Update approval status
            admin.approval_status = 'approved'
            db.session.commit()
            print("✅ Admin approval status updated to 'approved'")
        else:
            print("✅ Admin is already approved")
        
        # Verify the fix
        admin = User.query.filter_by(role='admin').first()
        print(f"Final status: {admin.approval_status}")
        print(f"Can login: {admin.is_active and admin.is_approved()}")

if __name__ == '__main__':
    fix_admin_approval()
