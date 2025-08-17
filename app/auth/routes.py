from flask import render_template, redirect, url_for, flash, request, jsonify, make_response
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from app.auth import bp
from app.models import User, TokenBlocklist, RecoveryCode, RecoveryAttempt
from app import db, limiter
from app.forms import LoginForm, RegistrationForm
from datetime import datetime, timedelta, UTC
import re
from functools import wraps

def redirect_if_authenticated(f):
    """Decorator to redirect authenticated users away from auth pages"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
                if user and user.is_active:
                    # User is authenticated, redirect to dashboard
                    if user.is_admin():
                        return redirect(url_for('admin.admin_dashboard'))
                    else:
                        return redirect(url_for('main.dashboard'))
        except:
            pass
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/register', methods=['GET', 'POST'])
@redirect_if_authenticated
# @limiter.limit("5 per minute")  # Temporarily disabled for testing
def register():
    """User registration endpoint"""
    if request.method == 'POST':
        data = request.get_json()
        
        # Validate input data
        email = data.get('email', '').strip()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        name = data.get('name', '').strip()
        
        # Validation
        errors = {}
        
        # Email validation
        if not email:
            errors['email'] = 'Email is required'
        elif not User.validate_email(email):
            errors['email'] = 'Invalid email format'
        elif User.query.filter_by(email=email).first():
            errors['email'] = 'Email already registered'
        
        # Password validation
        is_valid, password_msg = User.validate_password(password)
        if not is_valid:
            errors['password'] = password_msg
        
        # Confirm password
        if password != confirm_password:
            errors['confirm_password'] = 'Passwords do not match'
        
        # Name validation
        is_valid, name_msg = User.validate_name(name)
        if not is_valid:
            errors['name'] = name_msg
        
        if errors:
            return jsonify({'errors': errors}), 400
        
        # Create user
        try:
            user = User(email=email, name=name, has_submitted_feedback=False)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            # Generate recovery codes for the new user
            recovery_codes = RecoveryCode.generate_codes(user.id, count=10)
            
            # Create notification for new user registration
            from app.services.notification_service import send_admin_notification
            send_admin_notification(
                message=f'New user {name} ({email}) has registered on the platform.',
                type='registration',
                user_id=user.id,
                event_data={'user_id': user.id, 'email': email, 'name': name}
            )
            
            # Don't create tokens - user needs approval first
            # Don't set cookies - user needs approval first
            
            response = make_response(jsonify({
                'message': 'Registration successful! Your account is pending admin approval. You will be able to login once approved.',
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    'role': user.role,
                    'approval_status': 'pending'
                },
                'recovery_codes': recovery_codes,  # Include recovery codes
                'redirect': '/auth/login'  # Redirect to login page to wait for approval
            }))
            
            return response, 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': 'Registration failed. Please try again.'}), 500
    
    return render_template('auth/register.html')

@bp.route('/login', methods=['GET', 'POST'])
@redirect_if_authenticated
# @limiter.limit("5 per minute")  # Temporarily disabled for testing
def login():
    """User login endpoint"""
    if request.method == 'POST':
        data = request.get_json()
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validation
        errors = {}
        
        if not email:
            errors['email'] = 'Email is required'
        elif not User.validate_email(email):
            errors['email'] = 'Invalid email format'
        
        if not password:
            errors['password'] = 'Password is required'
        elif len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'
        
        if errors:
            return jsonify({'errors': errors}), 400
        
        # Authenticate user
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                return jsonify({'error': 'Account is deactivated'}), 403
            
            # Check approval status
            if user.is_pending():
                return jsonify({'error': 'Account pending approval. Please wait for admin to approve your account.'}), 403
            
            if user.is_rejected():
                return jsonify({'error': 'Account has been rejected. Please contact admin for more information.'}), 403
            
            # Create notification for user login
            from app.services.notification_service import send_admin_notification
            send_admin_notification(
                type='login',
                message=f'User {user.name} ({user.email}) has logged in.',
                user_id=user.id,
                event_data={'email': user.email, 'name': user.name}
            )
            
            # Create tokens
            access_token = create_access_token(identity=user.id)
            refresh_token = create_refresh_token(identity=user.id)
            
            response = make_response(jsonify({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    'role': user.role
                }
            }))
            
            # Set secure cookies (secure=False for HTTP development, httponly=False for JS access)
            response.set_cookie(
                'access_token_cookie',
                access_token,
                httponly=False,  # Set to False so JavaScript can read cookies
                secure=False,  # Set to False for HTTP development
                samesite='Lax',
                max_age=3600,  # 1 hour
                domain=None,  # Use current domain
                path='/'
            )
            
            response.set_cookie(
                'refresh_token_cookie',
                refresh_token,
                httponly=False,  # Set to False so JavaScript can read cookies
                secure=False,  # Set to False for HTTP development
                samesite='Lax',
                max_age=30*24*3600,  # 30 days
                domain=None,  # Use current domain
                path='/'
            )
            
            return response, 200
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
    
    return render_template('auth/login.html')

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout endpoint"""
    try:
        # Get JWT token
        jti = get_jwt()['jti']
        exp = get_jwt()['exp']
        
        # Add to blocklist
        blocklisted_token = TokenBlocklist(
            jti=jti,
            created_at=datetime.now(UTC),
            expires_at=datetime.fromtimestamp(exp)
        )
        db.session.add(blocklisted_token)
        db.session.commit()
        
        response = make_response(jsonify({'message': 'Logout successful'}))
        
        # Clear cookies
        response.delete_cookie('access_token_cookie')
        response.delete_cookie('refresh_token_cookie')
        
        return response, 200
        
    except Exception as e:
        return jsonify({'error': 'Logout failed'}), 500

@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token endpoint"""
    try:
        current_user_id = get_jwt_identity()
        
        # Create new access token
        new_access_token = create_access_token(identity=current_user_id)
        
        response = make_response(jsonify({'message': 'Token refreshed'}))
        
        # Set new access token cookie (secure=False for HTTP development, httponly=False for JS access)
        response.set_cookie(
            'access_token_cookie',
            new_access_token,
            httponly=False,  # Set to False so JavaScript can read cookies
            secure=False,  # Set to False for HTTP development
            samesite='Lax',
            max_age=3600,  # 1 hour
            domain=None,  # Use current domain
            path='/'
        )
        
        return response, 200
        
    except Exception as e:
        return jsonify({'error': 'Token refresh failed'}), 500

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user information"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name,
                'role': user.role,
                'avatar_filename': user.avatar_filename,
                'has_submitted_feedback': user.has_submitted_feedback,
                'approval_status': user.approval_status,
                'has_submitted_first_feedback': user.has_submitted_first_feedback
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user info'}), 500

@bp.route('/recovery', methods=['GET', 'POST'])
def recovery():
    """Password recovery using recovery codes"""
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email', '').strip()
        recovery_code = data.get('recovery_code', '').strip()
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Get client IP and user agent for logging
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        # Check rate limiting
        if RecoveryAttempt.is_rate_limited(email):
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'Too many recovery attempts. Please try again later.'
            }), 429
        
        # Validate email
        if not email or not User.validate_email(email):
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'If the details are correct, you\'ll proceed to reset your password.'
            }), 400
        
        # Find user
        user = User.query.filter_by(email=email).first()
        if not user:
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'If the details are correct, you\'ll proceed to reset your password.'
            }), 400
        
        # Validate recovery code
        if not recovery_code:
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'Recovery code is required.'
            }), 400
        
        # Verify recovery code
        valid_code = RecoveryCode.verify_code(user.id, recovery_code)
        if not valid_code:
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'If the details are correct, you\'ll proceed to reset your password.'
            }), 400
        
        # Validate new password
        is_valid, password_msg = User.validate_password(new_password)
        if not is_valid:
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': password_msg
            }), 400
        
        # Confirm password
        if new_password != confirm_password:
            RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'code_verification', False)
            db.session.commit()
            return jsonify({
                'error': 'Passwords do not match.'
            }), 400
        
        # Reset password and mark code as used
        user.set_password(new_password)
        valid_code.mark_used()
        
        # Log successful attempt
        RecoveryAttempt.log_attempt(email, ip_address, user_agent, 'password_reset', True)
        
        # Create notification for password reset
        from app.services.notification_service import send_admin_notification
        send_admin_notification(
            message=f'Password was reset for user {user.name} ({email}) using recovery code.',
            type='password_change',
            user_id=user.id,
            event_data={'email': email, 'method': 'recovery_code'}
        )
        
        return jsonify({
            'message': 'Password reset successful! You can now login with your new password.'
        }), 200
    
    return render_template('auth/recovery.html')

@bp.route('/api/user/status', methods=['GET'])
@jwt_required()
def check_user_status():
    """Check user status and determine if first feedback is needed"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check if user needs to submit first feedback
        if user.needs_first_feedback():
            return jsonify({
                'needs_first_feedback': True,
                'message': 'Please submit your first feedback to continue.',
                'redirect': '/feedback/submit'
            }), 200
        
        # User can access the system normally
        return jsonify({
            'needs_first_feedback': False,
            'can_access_system': True,
            'message': 'User can access system normally.'
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to check user status'}), 500

@bp.route('/api/recovery/check-email', methods=['POST'])
def check_recovery_email():
    """Check if email exists and has recovery codes (for rate limiting)"""
    data = request.get_json()
    email = data.get('email', '').strip()
    
    if not email or not User.validate_email(email):
        return jsonify({
            'error': 'Please enter a valid email address.'
        }), 400
    
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({
            'error': 'If the details are correct, you\'ll proceed to reset your password.'
        }), 400
    
    # Check if user has unused recovery codes
    unused_codes = RecoveryCode.query.filter_by(user_id=user.id, is_used=False).count()
    if unused_codes == 0:
        return jsonify({
            'error': 'No recovery codes available for this account.'
        }), 400
    
    return jsonify({
        'message': 'Email verified. Please enter your recovery code and new password.'
    }), 200
