"""
Integration tests for admin workflows
Tests admin notification management and user approval workflows
"""
import pytest
import json
from app.models import User, Feedback, Notification


class TestAdminWorkflows:
    """Test complete admin workflows"""
    
    def test_admin_notification_management_workflow(self, client, db_session):
        """Test admin fetching and managing notifications"""
        # Create admin user
        admin = User(
            name='Admin User',
            email='admin_workflow@example.com',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db_session.add(admin)
        db_session.commit()
        
        # Create regular user with pending approval
        user = User(
            name='Regular User',
            email='regular_workflow@example.com',
            role='user',
            approval_status='pending'
        )
        user.set_password('UserPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Create notification for admin
        notification = Notification(
            message='New user registration: Regular User',
            type='registration',
            user_id=user.id,
            recipient_role='admin'
        )
        db_session.add(notification)
        db_session.commit()
        
        # Login as admin
        login_data = {
            'email': 'admin_workflow@example.com',
            'password': 'AdminPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'Login successful' in data['message']
        
        # Fetch notifications
        response = client.get('/admin/api/notifications')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'notifications' in data
        assert len(data['notifications']) >= 1
        
        # Find the registration notification
        reg_notification = None
        for notif in data['notifications']:
            if notif['type'] == 'registration':
                reg_notification = notif
                break
        
        assert reg_notification is not None
        assert reg_notification['message'] == 'New user registration: Regular User'
        assert reg_notification['read'] is False
        
        # Mark notification as read
        response = client.post(f'/admin/api/notifications/{reg_notification["id"]}/read')
        
        assert response.status_code == 200
        
        # Verify notification is now read
        response = client.get('/admin/api/notifications')
        data = json.loads(response.data)
        
        for notif in data['notifications']:
            if notif['id'] == reg_notification['id']:
                assert notif['read'] is True
                break
    
    def test_admin_user_approval_workflow(self, client, db_session):
        """Test admin approving users"""
        # Create admin user
        admin = User(
            name='Admin User',
            email='admin_approval@example.com',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db_session.add(admin)
        db_session.commit()
        
        # Create pending user
        user = User(
            name='Pending User',
            email='pending_approval@example.com',
            role='user',
            approval_status='pending'
        )
        user.set_password('UserPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Create registration notification
        notification = Notification(
            message='New user registration: Pending User',
            type='registration',
            user_id=user.id,
            recipient_role='admin'
        )
        db_session.add(notification)
        db_session.commit()
        
        # Login as admin
        login_data = {
            'email': 'admin_approval@example.com',
            'password': 'AdminPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Approve user
        response = client.post(f'/admin/api/users/{user.id}/approve')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'User approved successfully' in data['message']
        
        # Verify user is now approved
        user = User.query.get(user.id)
        assert user.approval_status == 'approved'
        
        # Verify approval notification was created
        approval_notification = Notification.query.filter_by(
            user_id=user.id,
            type='user_approval'
        ).first()
        assert approval_notification is not None
        assert 'approved' in approval_notification.message.lower()
        
        # Verify old registration notification was deleted
        old_notification = Notification.query.filter_by(
            user_id=user.id,
            type='registration'
        ).first()
        assert old_notification is None
    
    def test_admin_user_rejection_workflow(self, client, db_session):
        """Test admin rejecting users"""
        # Create admin user
        admin = User(
            name='Admin User',
            email='admin_rejection@example.com',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db_session.add(admin)
        db_session.commit()
        
        # Create pending user
        user = User(
            name='Reject User',
            email='reject_workflow@example.com',
            role='user',
            approval_status='pending'
        )
        user.set_password('UserPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Create registration notification
        notification = Notification(
            message='New user registration: Reject User',
            type='registration',
            user_id=user.id,
            recipient_role='admin'
        )
        db_session.add(notification)
        db_session.commit()
        
        # Login as admin
        login_data = {
            'email': 'admin_rejection@example.com',
            'password': 'AdminPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Reject user
        response = client.post(f'/admin/api/users/{user.id}/reject')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'User rejected successfully' in data['message']
        
        # Verify user is now rejected
        user = User.query.get(user.id)
        assert user.approval_status == 'rejected'
        
        # Verify rejection notification was created
        rejection_notification = Notification.query.filter_by(
            user_id=user.id,
            type='user_rejection'
        ).first()
        assert rejection_notification is not None
        assert 'rejected' in rejection_notification.message.lower()
        
        # Verify old registration notification was deleted
        old_notification = Notification.query.filter_by(
            user_id=user.id,
            type='registration'
        ).first()
        assert old_notification is None
    
    def test_admin_access_control(self, client, db_session):
        """Test that only admins can access admin endpoints"""
        # Create regular user
        user = User(
            name='Regular User',
            email='regular_access@example.com',
            role='user',
            approval_status='approved'
        )
        user.set_password('UserPass123!')
        db_session.add(user)
        db_session.commit()
        
        # Login as regular user
        login_data = {
            'email': 'regular_access@example.com',
            'password': 'UserPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Try to access admin endpoints (should fail)
        response = client.get('/admin/api/notifications')
        assert response.status_code == 403
        
        response = client.get('/admin/api/users')
        assert response.status_code == 403
    
    def test_admin_dashboard_statistics(self, client, db_session):
        """Test admin dashboard statistics endpoint"""
        # Create admin user
        admin = User(
            name='Admin User',
            email='admin_stats@example.com',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db_session.add(admin)
        db_session.commit()
        
        # Create some test data
        user1 = User(
            name='User One',
            email='user1_stats@example.com',
            role='user',
            approval_status='approved'
        )
        user1.set_password('UserPass123!')
        db_session.add(user1)
        
        user2 = User(
            name='User Two',
            email='user2_stats@example.com',
            role='user',
            approval_status='pending'
        )
        user2.set_password('UserPass123!')
        db_session.add(user2)
        db_session.commit()
        
        # Create feedback
        feedback = Feedback(
            user_id=user1.id,
            text='Test feedback',
            rating=5,
            sentiment_label='positive',
            sentiment_score=0.8
        )
        db_session.add(feedback)
        db_session.commit()
        
        # Login as admin
        login_data = {
            'email': 'admin_stats@example.com',
            'password': 'AdminPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Get dashboard statistics
        response = client.get('/admin/api/dashboard/stats')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # Verify statistics
        assert 'total_users' in data
        assert 'pending_users' in data
        assert 'total_feedback' in data
        assert 'unread_notifications' in data
        
        # Should have at least 3 users (admin + 2 users)
        assert data['total_users'] >= 3
        assert data['pending_users'] >= 1
        assert data['total_feedback'] >= 1
    
    def test_admin_mark_all_notifications_read(self, client, db_session):
        """Test admin marking all notifications as read"""
        # Create admin user
        admin = User(
            name='Admin User',
            email='admin_mark_all@example.com',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db_session.add(admin)
        db_session.commit()
        
        # Create multiple unread notifications
        for i in range(3):
            notification = Notification(
                message=f'Test notification {i}',
                type='info',
                user_id=admin.id,
                recipient_role='admin',
                read=False
            )
            db_session.add(notification)
        db_session.commit()
        
        # Login as admin
        login_data = {
            'email': 'admin_mark_all@example.com',
            'password': 'AdminPass123!'
        }
        
        response = client.post('/auth/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        
        # Mark all notifications as read
        response = client.post('/admin/api/notifications/mark-all-read')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'All notifications marked as read' in data['message']
        
        # Verify all notifications are now read
        unread_notifications = Notification.query.filter_by(
            recipient_role='admin',
            read=False
        ).all()
        assert len(unread_notifications) == 0
