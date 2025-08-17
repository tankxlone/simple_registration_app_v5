from flask import render_template, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.admin import bp
from app.models import User, Feedback, Notification
from app import db
from datetime import datetime, UTC
import pytz
import csv
import io
from functools import wraps


def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            print(f"DEBUG: admin_required - checking JWT identity...")
            user_id = get_jwt_identity()
            print(f"DEBUG: admin_required - user_id: {user_id}")
            if user_id:
                user = User.query.get(user_id)
                print(f"DEBUG: admin_required - user found: {user.name if user else 'None'}")
                print(f"DEBUG: admin_required - user role: {user.role if user else 'None'}")
                print(f"DEBUG: admin_required - is_admin: {user.is_admin() if user else 'None'}")
                if not user or not user.is_admin():
                    print(f"DEBUG: admin_required - Access denied: user={user is not None}, is_admin={user.is_admin() if user else False}")
                    return jsonify({'error': 'Admin access required'}), 403
                return f(*args, **kwargs)
            else:
                print(f"DEBUG: admin_required - No user_id in token")
                return jsonify({'error': 'Invalid token'}), 401
        except Exception as e:
            print(f"DEBUG: admin_required error: {e}")
            return jsonify({'error': 'Authentication failed'}), 401
    return decorated_function

@bp.route('/dashboard')
@jwt_required()
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    try:
        # Get statistics
        total_users = User.query.count()
        total_feedback = Feedback.query.count()
        active_users = User.query.filter_by(is_active=True).count()
        feedback_submitted = User.query.filter_by(has_submitted_feedback=True).count()
        pending_feedback = total_users - feedback_submitted
        feedback_rate = (feedback_submitted / total_users * 100) if total_users > 0 else 0
        
        # Get average rating
        avg_rating = db.session.query(db.func.avg(Feedback.rating)).scalar() or 0
        
        # Get sentiment distribution
        sentiment_stats = db.session.query(
            Feedback.sentiment_label,
            db.func.count(Feedback.id)
        ).group_by(Feedback.sentiment_label).all()
        
        # Get recent feedback
        recent_feedback = Feedback.query.order_by(Feedback.created_at.desc()).limit(10).all()
        
        feedback_data = []
        for feedback in recent_feedback:
            user = User.query.get(feedback.user_id)
            feedback_data.append({
                'id': feedback.id,
                'user_name': user.name if user else 'Unknown',
                'user_email': user.email if user else 'Unknown',
                'text': feedback.text[:100] + '...' if len(feedback.text) > 100 else feedback.text,
                'rating': feedback.rating,
                'sentiment': feedback.get_final_sentiment()[0],
                'created_at': feedback.created_at.strftime('%Y-%m-%d %H:%M'),
                'is_corrected': feedback.is_corrected
            })
        
        return render_template('admin/dashboard.html',
                             total_users=total_users,
                             total_feedback=total_feedback,
                             active_users=active_users,
                             feedback_submitted=feedback_submitted,
                             pending_feedback=pending_feedback,
                             feedback_rate=feedback_rate,
                             avg_rating=avg_rating,
                             sentiment_distribution=dict(sentiment_stats),
                             recent_feedback=feedback_data)
        
    except Exception as e:
        current_app.logger.error(f"Admin dashboard error: {e}")
        return jsonify({'error': 'Failed to load admin dashboard'}), 500

@bp.route('/users')
@jwt_required()
@admin_required
def manage_users_page():
    """Manage users page - HTML view"""
    return render_template('admin/users.html')

@bp.route('/api/users')
@jwt_required()
@admin_required
def manage_users():
    """Manage users page"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        limit = request.args.get('limit', type=int)  # Support limit parameter
        search = request.args.get('search', '').strip()
        
        # Build query with search
        query = User.query
        if search:
            search_filter = f"%{search}%"
            query = query.filter(
                db.or_(
                    User.name.ilike(search_filter),
                    User.email.ilike(search_filter)
                )
            )
        
        # If limit is specified, use it instead of pagination
        if limit:
            users_list = query.order_by(User.created_at.desc()).limit(limit).all()
            users_data = []
            for user in users_list:
                users_data.append({
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    'role': user.role,
                    'is_active': user.is_active,
                    'approval_status': user.approval_status,
                    'has_submitted_first_feedback': user.has_submitted_first_feedback,
                    'created_at': user.created_at.strftime('%Y-%m-%d'),
                    'feedback_count': user.feedback.count()
                })
            
            return jsonify({
                'users': users_data,
                'total': len(users_data),
                'limit': limit
            })
        
        # Otherwise use pagination
        users_pagination = query.order_by(User.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        users_list = []
        for user in users_pagination.items:
            users_list.append({
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'role': user.role,
                'is_active': user.is_active,
                'approval_status': user.approval_status,
                'has_submitted_first_feedback': user.has_submitted_first_feedback,
                'created_at': user.created_at.strftime('%Y-%m-%d'),
                'feedback_count': user.feedback.count()
            })
        
        return jsonify({
            'users': users_list,
            'total': users_pagination.total,
            'pages': users_pagination.pages,
            'current_page': page,
            'per_page': per_page
        })
        
    except Exception as e:
        current_app.logger.error(f"User management error: {e}")
        return jsonify({'error': 'Failed to load users'}), 500

@bp.route('/users/<string:user_id>/toggle-status', methods=['POST'])
@jwt_required()
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status"""
    try:
        print(f"DEBUG: toggle_user_status called with user_id: {user_id}")
        user = User.query.get_or_404(user_id)
        print(f"DEBUG: Found user: {user.name}, current is_active: {user.is_active}")
        
        # Get current user ID using Flask-JWT-Extended
        current_user_id = get_jwt_identity()
        print(f"DEBUG: current_user_id from token: {current_user_id}")
        
        # Prevent admin from deactivating themselves
        if user.id == current_user_id:
            return jsonify({'error': 'Cannot deactivate your own account'}), 400
        
        print(f"DEBUG: Toggling user status from {user.is_active} to {not user.is_active}")
        user.is_active = not user.is_active
        db.session.commit()
        print(f"DEBUG: Status updated successfully")
        
        # Create notification for account status change
        from app.services.notification_service import send_admin_notification
        status_action = "activated" if user.is_active else "deactivated"
        send_admin_notification(
            message=f"User {user.name} ({user.email}) account has been {status_action}.",
            type='account_deactivation' if not user.is_active else 'profile_update',
            user_id=user.id,
            event_data={'email': user.email, 'name': user.name, 'action': status_action}
        )
        
        return jsonify({
            'message': f"User {'activated' if user.is_active else 'deactivated'} successfully",
            'is_active': user.is_active
        }), 200
        
    except Exception as e:
        print(f"DEBUG: Exception in toggle_user_status: {e}")
        db.session.rollback()
        current_app.logger.error(f"User status toggle error: {e}")
        return jsonify({'error': 'Failed to update user status'}), 500

@bp.route('/users/<string:user_id>/change-role', methods=['POST'])
@jwt_required()
@admin_required
def change_user_role(user_id):
    """Change user role"""
    try:
        user = User.query.get_or_404(user_id)
        new_role = request.json.get('role')
        
        if new_role not in ['user', 'admin']:
            return jsonify({'error': 'Invalid role'}), 400
        
        # Get current user ID using Flask-JWT-Extended
        current_user_id = get_jwt_identity()
        

        
        # Prevent admin from changing their own role
        if user.id == current_user_id:
            return jsonify({'error': 'Cannot change your own role'}), 400
        
        user.role = new_role
        db.session.commit()
        
        # Create notification for role change
        from app.services.notification_service import send_admin_notification
        send_admin_notification(
            message=f"User {user.name} ({user.email}) role has been changed to {new_role}.",
            type='profile_update',
            user_id=user.id,
            event_data={'email': user.email, 'name': user.name, 'old_role': user.role, 'new_role': new_role}
        )
        
        return jsonify({
            'message': f"User role changed to {new_role}",
            'role': new_role
        }), 200
        
    except Exception as e:
        print(f"DEBUG: Exception in change_user_role: {e}")
        db.session.rollback()
        current_app.logger.error(f"User role change error: {e}")
        return jsonify({'error': 'Failed to change user role'}), 500

@bp.route('/users/<string:user_id>/approve', methods=['POST'])
@jwt_required()
@admin_required
def approve_user(user_id):
    """Approve a pending user account"""
    try:
        user = User.query.get_or_404(user_id)
        
        if user.approval_status != 'pending':
            return jsonify({'error': 'User is not pending approval'}), 400
        
        user.approval_status = 'approved'
        db.session.commit()
        
        # Delete old registration notification for this user
        from app.models import Notification
        old_registration_notifications = Notification.query.filter_by(
            type='registration',
            user_id=user.id
        ).all()
        
        for old_notification in old_registration_notifications:
            db.session.delete(old_notification)
            print(f"DEBUG: Deleted old registration notification: {old_notification.id}")
        
        db.session.commit()
        
        # Create notification for user approval
        from app.services.notification_service import send_admin_notification
        print(f"DEBUG: About to send admin notification for user approval: {user.name}")
        notification = send_admin_notification(
            message=f"User {user.name} ({user.email}) has been approved.",
            type='user_approval',
            user_id=user.id,
            event_data={'email': user.email, 'name': user.name, 'action': 'approved'}
        )
        print(f"DEBUG: Notification sent result: {notification}")
        
        return jsonify({
            'message': f"User {user.name} has been approved successfully",
            'approval_status': 'approved'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"User approval error: {e}")
        return jsonify({'error': 'Failed to approve user'}), 500

@bp.route('/users/<string:user_id>/reject', methods=['POST'])
@jwt_required()
@admin_required
def reject_user(user_id):
    """Reject a pending user account"""
    try:
        user = User.query.get_or_404(user_id)
        
        if user.approval_status != 'pending':
            return jsonify({'error': 'User is not pending approval'}), 400
        
        user.approval_status = 'rejected'
        db.session.commit()
        
        # Delete old registration notification for this user
        from app.models import Notification
        old_registration_notifications = Notification.query.filter_by(
            type='registration',
            user_id=user.id
        ).all()
        
        for old_notification in old_registration_notifications:
            db.session.delete(old_notification)
            print(f"DEBUG: Deleted old registration notification: {old_notification.id}")
        
        db.session.commit()
        
        # Create notification for user rejection
        from app.services.notification_service import send_admin_notification
        send_admin_notification(
            message=f"User {user.name} ({user.email}) has been rejected.",
            type='user_rejection',
            user_id=user.id,
            event_data={'email': user.email, 'name': user.name, 'action': 'rejected'}
        )
        
        return jsonify({
            'message': f"User {user.name} has been rejected",
            'approval_status': 'rejected'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"User rejection error: {e}")
        return jsonify({'error': 'Failed to reject user'}), 500

@bp.route('/feedback')
@jwt_required()
@admin_required
def manage_feedback_page():
    """Manage feedback page - HTML view"""
    return render_template('admin/feedback.html')

@bp.route('/api/feedback')
@jwt_required()
@admin_required
def manage_feedback():
    """Manage feedback page"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        limit = request.args.get('limit', type=int)  # Support limit parameter
        sentiment_filter = request.args.get('sentiment', '').strip()
        search = request.args.get('search', '').strip()
        
        # Build query with filters
        query = Feedback.query
        
        # Apply sentiment filter
        if sentiment_filter:
            # Check both original and corrected sentiment
            query = query.filter(
                db.or_(
                    Feedback.sentiment_label == sentiment_filter,
                    Feedback.admin_corrected_label == sentiment_filter
                )
            )
        
        # Apply search filter
        if search:
            search_filter = f"%{search}%"
            query = query.filter(
                db.or_(
                    Feedback.text.ilike(search_filter),
                    User.name.ilike(search_filter),
                    User.email.ilike(search_filter)
                )
            ).join(User)  # Join with User table for name/email search
        
        # If limit is specified, use it instead of pagination
        if limit:
            feedback_list = query.order_by(Feedback.created_at.desc()).limit(limit).all()
            feedback_data = []
            for feedback in feedback_list:
                user = User.query.get(feedback.user_id)
                feedback_data.append({
                    'id': feedback.id,
                    'user_name': user.name if user else 'Unknown',
                    'user_email': user.email if user else 'Unknown',
                    'text': feedback.text,
                    'rating': feedback.rating,
                    'sentiment': feedback.get_final_sentiment()[0],
                    'confidence': feedback.get_final_sentiment()[1],
                    'created_at': feedback.created_at.strftime('%Y-%m-%d %H:%M'),
                    'is_corrected': feedback.is_corrected,
                    'admin_corrected_label': feedback.admin_corrected_label
                })
            
            return jsonify({
                'feedback': feedback_data,
                'total': len(feedback_data),
                'limit': limit
            })
        
        # Otherwise use pagination
        feedback_pagination = query.order_by(Feedback.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        feedback_list = []
        for feedback in feedback_pagination.items:
            user = User.query.get(feedback.user_id)
            feedback_list.append({
                'id': feedback.id,
                'user_name': user.name if user else 'Unknown',
                'user_email': user.email if user else 'Unknown',
                'text': feedback.text,
                'rating': feedback.rating,
                'sentiment': feedback.get_final_sentiment()[0],
                'confidence': feedback.get_final_sentiment()[1],
                'created_at': feedback.created_at.strftime('%Y-%m-%d %H:%M'),
                'is_corrected': feedback.is_corrected,
                'admin_corrected_label': feedback.admin_corrected_label
            })
        
        return jsonify({
            'feedback': feedback_list,
            'total': feedback_pagination.total,
            'pages': feedback_pagination.pages,
            'current_page': page,
            'per_page': per_page
        })
        
    except Exception as e:
        current_app.logger.error(f"Feedback management error: {e}")
        return jsonify({'error': 'Failed to load feedback'}), 500

@bp.route('/feedback/<string:feedback_id>/correct', methods=['POST'])
@jwt_required()
@admin_required
def correct_feedback_sentiment(feedback_id):
    """Correct feedback sentiment analysis"""
    try:
        feedback = Feedback.query.get_or_404(feedback_id)
        
        data = request.get_json()
        new_label = data.get('sentiment_label')
        new_score = data.get('sentiment_score')
        
        if new_label not in ['positive', 'negative', 'neutral']:
            return jsonify({'error': 'Invalid sentiment label'}), 400
        
        try:
            new_score = float(new_score)
            if not (0.0 <= new_score <= 1.0):
                return jsonify({'error': 'Sentiment score must be between 0 and 1'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid sentiment score'}), 400
        
        # Update feedback
        feedback.admin_corrected_label = new_label
        feedback.admin_corrected_score = new_score
        feedback.is_corrected = True
        feedback.updated_at = datetime.now(UTC)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Sentiment corrected successfully',
            'feedback': {
                'id': feedback.id,
                'corrected_label': new_label,
                'corrected_score': new_score
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Sentiment correction error: {e}")
        return jsonify({'error': 'Failed to correct sentiment'}), 500

@bp.route('/feedback/<string:feedback_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_feedback(feedback_id):
    """Delete feedback entry"""
    try:
        feedback = Feedback.query.get_or_404(feedback_id)
        
        # Delete the feedback
        db.session.delete(feedback)
        db.session.commit()
        
        return jsonify({'message': 'Feedback deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Feedback deletion error: {e}")
        return jsonify({'error': 'Failed to delete feedback'}), 500

@bp.route('/export/feedback.csv')
@jwt_required()
@admin_required
def export_feedback_csv():
    """Export feedback data to CSV"""
    try:
        # Get all feedback
        feedback_list = Feedback.query.order_by(Feedback.created_at.desc()).all()
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'ID', 'User Email', 'User Name', 'Text', 'Rating', 
            'Original Sentiment', 'Original Score', 'Corrected Sentiment', 
            'Corrected Score', 'Is Corrected', 'Created At'
        ])
        
        # Write data
        for feedback in feedback_list:
            user = User.query.get(feedback.user_id)
            writer.writerow([
                feedback.id,
                user.email if user else 'Unknown',
                user.name if user else 'Unknown',
                feedback.text,
                feedback.rating,
                feedback.sentiment_label,
                feedback.sentiment_score,
                feedback.admin_corrected_label or '',
                feedback.admin_corrected_score or '',
                feedback.is_corrected,
                feedback.created_at.strftime('%Y-%m-%d %H:%M')
            ])
        
        # Prepare response
        output.seek(0)
        
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'feedback_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
        
    except Exception as e:
        current_app.logger.error(f"CSV export error: {e}")
        return jsonify({'error': 'Failed to export CSV'}), 500

@bp.route('/notifications')
@jwt_required()
@admin_required
def manage_notifications_page():
    """Manage notifications page - HTML view"""
    return render_template('admin/notifications.html')

@bp.route('/api/notifications')
@jwt_required()
@admin_required
def manage_notifications():
    """Get notifications with pagination"""
    print(f"DEBUG: manage_notifications - function called")
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        notification_type = request.args.get('type', '').strip()  # Add type filter support
        
        query = Notification.query
        
        if unread_only:
            query = query.filter_by(read=False)
        
        if notification_type:  # Apply type filter if specified
            query = query.filter_by(type=notification_type)
        
        notifications_pagination = query.order_by(Notification.timestamp.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        notifications_list = []
        for notification in notifications_pagination.items:
            user = User.query.get(notification.user_id) if notification.user_id else None
            notifications_list.append({
                'id': notification.id,
                'type': notification.type,
                'message': notification.message,
                'user_name': user.name if user else 'System',
                'user_email': user.email if user else 'N/A',
                'event_data': notification.event_data,
                'is_read': notification.read,
                'created_at': notification.timestamp.strftime('%Y-%m-%d %H:%M'),
                'created_at_relative': _get_relative_time(notification.timestamp)
            })
        
        return jsonify({
            'notifications': notifications_list,
            'total': notifications_pagination.total,
            'pages': notifications_pagination.pages,
            'current_page': page,
            'per_page': per_page,
            'unread_count': Notification.get_unread_count_for_role('admin')
        })
        
    except Exception as e:
        current_app.logger.error(f"Notification management error: {e}")
        return jsonify({'error': 'Failed to load notifications'}), 500

@bp.route('/api/notifications/<string:notification_id>/mark-read', methods=['POST'])
@jwt_required()
@admin_required
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    try:
        notification = Notification.query.get_or_404(notification_id)
        notification.read= True
        db.session.commit()
        
        return jsonify({
            'message': 'Notification marked as read',
            'unread_count': Notification.get_unread_count_for_role('admin')
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Mark notification read error: {e}")
        return jsonify({'error': 'Failed to mark notification as read'}), 500

@bp.route('/api/notifications/mark-all-read', methods=['POST'])
@jwt_required()
@admin_required
def mark_all_notifications_read():
    """Mark all notifications as read"""
    try:
        Notification.query.filter_by(read=False).update({'read': True})
        db.session.commit()
        
        return jsonify({
            'message': 'All notifications marked as read',
            'unread_count': 0
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Mark all notifications read error: {e}")
        return jsonify({'error': 'Failed to mark notifications as read'}), 500

@bp.route('/api/notifications/stats')
@jwt_required()
@admin_required
def notification_stats():
    """Get notification statistics"""
    try:
        total_notifications = Notification.query.count()
        unread_count = Notification.get_unread_count_for_role('admin')
        
        # Get notification type distribution
        event_stats = db.session.query(
            Notification.type,
            db.func.count(Notification.id)
        ).group_by(Notification.type).all()
        
        # Get recent activity (last 24 hours)
        from datetime import timedelta
        yesterday = datetime.now(UTC) - timedelta(days=1)
        recent_count = Notification.query.filter(Notification.timestamp >= yesterday).count()
        
        return jsonify({
            'total_notifications': total_notifications,
            'unread_count': unread_count,
            'recent_count': recent_count,
            'event_distribution': dict(event_stats)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Notification stats error: {e}")
        return jsonify({'error': 'Failed to load notification statistics'}), 500

@bp.route('/api/stats')
@jwt_required()
@admin_required
def admin_stats():
    """Get admin dashboard statistics"""
    try:
        total_users = User.query.count()
        total_feedback = Feedback.query.count()
        active_users = User.query.filter_by(is_active=True).count()
        feedback_submitted = User.query.filter_by(has_submitted_feedback=True).count()
        
        # Get average rating
        avg_rating = db.session.query(db.func.avg(Feedback.rating)).scalar() or 0
        
        # Get recent users (last 5)
        recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
        recent_users_data = []
        for user in recent_users:
            recent_users_data.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'is_active': user.is_active,
                'created_at': user.created_at.strftime('%Y-%m-%d %H:%M') if user.created_at else None
            })
        
        # Get recent feedback (last 5)
        recent_feedback = Feedback.query.order_by(Feedback.created_at.desc()).limit(5).all()
        recent_feedback_data = []
        for feedback in recent_feedback:
            user = User.query.get(feedback.user_id)
            recent_feedback_data.append({
                'id': feedback.id,
                'user_name': user.name if user else 'Unknown',
                'user_email': user.email if user else 'Unknown',
                'text': feedback.text[:100] + '...' if len(feedback.text) > 100 else feedback.text,
                'rating': feedback.rating,
                'sentiment': feedback.get_final_sentiment()[0],
                'sentiment_label': feedback.get_final_sentiment()[0].title(),
                'created_at': feedback.created_at.strftime('%Y-%m-%d %H:%M') if feedback.created_at else None,
                'is_corrected': feedback.is_corrected
            })
        
        return jsonify({
            'total_users': total_users,
            'total_feedback': total_feedback,
            'active_users': active_users,
            'feedback_submitted': feedback_submitted,
            'average_rating': float(avg_rating),
            'recent_users': recent_users_data,
            'recent_feedback': recent_feedback_data
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Admin stats error: {e}")
        return jsonify({'error': 'Failed to load admin statistics'}), 500


def _get_relative_time(dt):
    """Get relative time string in IST timezone (e.g., '2 hours ago')"""
    # Convert UTC to IST
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    
    # If dt is naive (no timezone), assume it's UTC and convert to IST
    if dt.tzinfo is None:
        dt = pytz.utc.localize(dt).astimezone(ist)
    else:
        dt = dt.astimezone(ist)
    
    diff = now - dt
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        return "Just now"
