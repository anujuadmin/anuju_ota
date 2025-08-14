from flask import Blueprint, request, jsonify
from src.services.auth_service import AuthService
from src.services.sms_service import SMSService
from src.models.user import db, User
from datetime import datetime, timedelta
import uuid

auth_bp = Blueprint('auth', __name__)
auth_service = AuthService()
sms_service = SMSService()

@auth_bp.route('/config', methods=['GET'])
def get_auth_config():
    """Get authentication configuration"""
    try:
        config = auth_service.get_auth_config()
        return jsonify(config), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        required_fields = ['email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        first_name = data['first_name'].strip()
        last_name = data['last_name'].strip()
        phone = data.get('phone', '').strip()
        
        # Validate email format
        if not auth_service.validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'User with this email already exists'}), 409
        
        # Validate password strength
        password_validation = auth_service.validate_password_strength(password)
        if not password_validation['valid']:
            return jsonify({
                'error': 'Password does not meet requirements',
                'details': password_validation['errors']
            }), 400
        
        # Hash password
        hashed_password = auth_service.hash_password(password)
        
        # Create new user
        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=hashed_password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_verified=False,
            role='user'
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Generate verification code
        verification_code = auth_service.generate_verification_code()
        user.verification_code = verification_code
        user.verification_code_expires = datetime.utcnow() + timedelta(hours=24)
        db.session.commit()
        
        # Send verification SMS if phone provided
        if phone:
            sms_result = sms_service.send_sms(
                phone,
                f"Welcome to Anuju Travel! Your verification code is: {verification_code}"
            )
        
        # Generate JWT token
        token = auth_service.generate_token({
            'user_id': user.user_id,
            'email': user.email,
            'role': user.role
        })
        
        return jsonify({
            'message': 'User registered successfully',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role
            },
            'token': token,
            'verification_required': not user.is_verified
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        
        required_fields = ['email', 'password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        # Find user
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not auth_service.verify_password(password, user.password_hash):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Update last login (temporarily disabled due to database permissions)
        # user.last_login = datetime.utcnow()
        # db.session.commit()
        
        # Generate JWT token
        token = auth_service.generate_token({
            'user_id': user.user_id,
            'email': user.email,
            'role': user.role
        })
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role,
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'token': token
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/google', methods=['POST'])
def google_oauth():
    """Google OAuth login"""
    try:
        data = request.get_json()
        
        if 'id_token' not in data:
            return jsonify({'error': 'Missing Google ID token'}), 400
        
        id_token = data['id_token']
        
        # Verify Google token
        result = auth_service.verify_google_token(id_token)
        if not result['success']:
            return jsonify({'error': result['error']}), 400
        
        user_info = result['user_info']
        
        # Check if user exists
        user = User.query.filter_by(email=user_info['email']).first()
        
        if user:
            # Update Google ID if not set
            if not user.google_id:
                user.google_id = user_info['google_id']
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
        else:
            # Create new user
            user = User(
                user_id=str(uuid.uuid4()),
                email=user_info['email'],
                first_name=user_info.get('first_name', ''),
                last_name=user_info.get('last_name', ''),
                google_id=user_info['google_id'],
                is_verified=user_info.get('email_verified', False),
                role='user'
            )
            
            db.session.add(user)
            db.session.commit()
        
        # Generate JWT token
        token = auth_service.generate_token({
            'user_id': user.user_id,
            'email': user.email,
            'role': user.role
        })
        
        return jsonify({
            'message': 'Google login successful',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role
            },
            'token': token,
            'is_new_user': not bool(user.last_login)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/facebook', methods=['POST'])
def facebook_oauth():
    """Facebook OAuth login"""
    try:
        data = request.get_json()
        
        if 'access_token' not in data:
            return jsonify({'error': 'Missing Facebook access token'}), 400
        
        access_token = data['access_token']
        
        # Verify Facebook token
        result = auth_service.verify_facebook_token(access_token)
        if not result['success']:
            return jsonify({'error': result['error']}), 400
        
        user_info = result['user_info']
        
        # Check if user exists
        user = User.query.filter_by(email=user_info['email']).first()
        
        if user:
            # Update Facebook ID if not set
            if not user.facebook_id:
                user.facebook_id = user_info['facebook_id']
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
        else:
            # Create new user
            user = User(
                user_id=str(uuid.uuid4()),
                email=user_info['email'],
                first_name=user_info.get('first_name', ''),
                last_name=user_info.get('last_name', ''),
                facebook_id=user_info['facebook_id'],
                is_verified=True,  # Assume Facebook emails are verified
                role='user'
            )
            
            db.session.add(user)
            db.session.commit()
        
        # Generate JWT token
        token = auth_service.generate_token({
            'user_id': user.user_id,
            'email': user.email,
            'role': user.role
        })
        
        return jsonify({
            'message': 'Facebook login successful',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role
            },
            'token': token,
            'is_new_user': not bool(user.last_login)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/verify', methods=['POST'])
def verify_account():
    """Verify user account with code"""
    try:
        data = request.get_json()
        
        required_fields = ['email', 'verification_code']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        email = data['email'].lower().strip()
        verification_code = data['verification_code'].strip()
        
        # Find user
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check verification code
        if user.verification_code != verification_code:
            return jsonify({'error': 'Invalid verification code'}), 400
        
        # Check if code is expired
        if user.verification_code_expires and user.verification_code_expires < datetime.utcnow():
            return jsonify({'error': 'Verification code has expired'}), 400
        
        # Mark user as verified
        user.is_verified = True
        user.verification_code = None
        user.verification_code_expires = None
        db.session.commit()
        
        return jsonify({
            'message': 'Account verified successfully',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'is_verified': user.is_verified
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    try:
        data = request.get_json()
        
        if 'email' not in data:
            return jsonify({'error': 'Missing email field'}), 400
        
        email = data['email'].lower().strip()
        
        # Find user
        user = User.query.filter_by(email=email).first()
        if not user:
            # Don't reveal if email exists or not
            return jsonify({'message': 'If the email exists, a reset link has been sent'}), 200
        
        # Generate reset token
        reset_token = auth_service.generate_reset_token(user.user_id)
        
        # Store reset token (in production, you'd send this via email)
        user.reset_token = reset_token
        user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        db.session.commit()
        
        # Send SMS if phone available
        if user.phone:
            reset_code = auth_service.generate_verification_code()
            user.verification_code = reset_code
            user.verification_code_expires = datetime.utcnow() + timedelta(hours=1)
            db.session.commit()
            
            sms_result = sms_service.send_sms(
                user.phone,
                f"Anuju Travel password reset code: {reset_code}. Valid for 1 hour."
            )
        
        return jsonify({
            'message': 'If the email exists, a reset link has been sent',
            'reset_token': reset_token  # In production, this would be sent via email
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token"""
    try:
        data = request.get_json()
        
        required_fields = ['reset_token', 'new_password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        reset_token = data['reset_token']
        new_password = data['new_password']
        
        # Verify reset token
        result = auth_service.verify_reset_token(reset_token)
        if not result['success']:
            return jsonify({'error': result['error']}), 400
        
        user_id = result['user_id']
        
        # Find user
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Validate new password
        password_validation = auth_service.validate_password_strength(new_password)
        if not password_validation['valid']:
            return jsonify({
                'error': 'Password does not meet requirements',
                'details': password_validation['errors']
            }), 400
        
        # Update password
        user.password_hash = auth_service.hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires = None
        db.session.commit()
        
        return jsonify({'message': 'Password reset successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh JWT token"""
    try:
        data = request.get_json()
        
        if 'token' not in data:
            return jsonify({'error': 'Missing token field'}), 400
        
        token = data['token']
        
        # Refresh token
        result = auth_service.refresh_token(token)
        if not result['success']:
            return jsonify({'error': result['error']}), 401
        
        return jsonify({
            'message': 'Token refreshed successfully',
            'token': result['token']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@auth_service.require_auth
def get_profile():
    """Get user profile"""
    try:
        user_id = request.current_user['user_id']
        
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['PUT'])
@auth_service.require_auth
def update_profile():
    """Update user profile"""
    try:
        user_id = request.current_user['user_id']
        data = request.get_json()
        
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Update allowed fields
        if 'first_name' in data:
            user.first_name = data['first_name'].strip()
        
        if 'last_name' in data:
            user.last_name = data['last_name'].strip()
        
        if 'phone' in data:
            user.phone = data['phone'].strip()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': {
                'user_id': user.user_id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_verified': user.is_verified,
                'role': user.role
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/change-password', methods=['POST'])
@auth_service.require_auth
def change_password():
    """Change user password"""
    try:
        user_id = request.current_user['user_id']
        data = request.get_json()
        
        required_fields = ['current_password', 'new_password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        current_password = data['current_password']
        new_password = data['new_password']
        
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify current password
        if not auth_service.verify_password(current_password, user.password_hash):
            return jsonify({'error': 'Current password is incorrect'}), 400
        
        # Validate new password
        password_validation = auth_service.validate_password_strength(new_password)
        if not password_validation['valid']:
            return jsonify({
                'error': 'Password does not meet requirements',
                'details': password_validation['errors']
            }), 400
        
        # Update password
        user.password_hash = auth_service.hash_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

