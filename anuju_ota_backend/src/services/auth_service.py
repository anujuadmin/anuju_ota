"""
Authentication service for user registration, login, and social authentication
Supports email/password, Google OAuth, and Facebook OAuth
"""

import os
import jwt
import bcrypt
import requests
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app
import secrets
import string

class AuthService:
    """Authentication and authorization service"""
    
    def __init__(self):
        self.secret_key = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
        self.algorithm = 'HS256'
        self.token_expiry_hours = 24
        
        # Google OAuth configuration
        self.google_client_id = os.getenv('GOOGLE_CLIENT_ID')
        self.google_client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
        
        # Facebook OAuth configuration
        self.facebook_app_id = os.getenv('FACEBOOK_APP_ID')
        self.facebook_app_secret = os.getenv('FACEBOOK_APP_SECRET')
    
    def hash_password(self, password):
        """Hash a password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password, hashed_password):
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def generate_token(self, user_data):
        """Generate JWT token for user"""
        payload = {
            'user_id': user_data['user_id'],
            'email': user_data['email'],
            'role': user_data.get('role', 'user'),
            'exp': datetime.utcnow() + timedelta(hours=self.token_expiry_hours),
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def verify_token(self, token):
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return {
                'success': True,
                'payload': payload
            }
        except jwt.ExpiredSignatureError:
            return {
                'success': False,
                'error': 'Token has expired'
            }
        except jwt.InvalidTokenError:
            return {
                'success': False,
                'error': 'Invalid token'
            }
    
    def generate_reset_token(self, user_id):
        """Generate password reset token"""
        payload = {
            'user_id': user_id,
            'type': 'password_reset',
            'exp': datetime.utcnow() + timedelta(hours=1),  # 1 hour expiry
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def verify_reset_token(self, token):
        """Verify password reset token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            if payload.get('type') != 'password_reset':
                return {
                    'success': False,
                    'error': 'Invalid token type'
                }
            
            return {
                'success': True,
                'user_id': payload['user_id']
            }
        except jwt.ExpiredSignatureError:
            return {
                'success': False,
                'error': 'Reset token has expired'
            }
        except jwt.InvalidTokenError:
            return {
                'success': False,
                'error': 'Invalid reset token'
            }
    
    def generate_verification_code(self, length=6):
        """Generate email/SMS verification code"""
        digits = string.digits
        return ''.join(secrets.choice(digits) for _ in range(length))
    
    def verify_google_token(self, id_token):
        """Verify Google OAuth ID token"""
        try:
            # Verify token with Google
            response = requests.get(
                f'https://oauth2.googleapis.com/tokeninfo?id_token={id_token}'
            )
            
            if response.status_code != 200:
                return {
                    'success': False,
                    'error': 'Invalid Google token'
                }
            
            token_data = response.json()
            
            # Verify audience (client ID)
            if token_data.get('aud') != self.google_client_id:
                return {
                    'success': False,
                    'error': 'Invalid token audience'
                }
            
            # Extract user information
            user_info = {
                'google_id': token_data.get('sub'),
                'email': token_data.get('email'),
                'name': token_data.get('name'),
                'first_name': token_data.get('given_name'),
                'last_name': token_data.get('family_name'),
                'picture': token_data.get('picture'),
                'email_verified': token_data.get('email_verified', False)
            }
            
            return {
                'success': True,
                'user_info': user_info
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_facebook_token(self, access_token):
        """Verify Facebook access token"""
        try:
            # Verify token with Facebook
            response = requests.get(
                f'https://graph.facebook.com/me',
                params={
                    'access_token': access_token,
                    'fields': 'id,name,email,first_name,last_name,picture'
                }
            )
            
            if response.status_code != 200:
                return {
                    'success': False,
                    'error': 'Invalid Facebook token'
                }
            
            user_data = response.json()
            
            # Extract user information
            user_info = {
                'facebook_id': user_data.get('id'),
                'email': user_data.get('email'),
                'name': user_data.get('name'),
                'first_name': user_data.get('first_name'),
                'last_name': user_data.get('last_name'),
                'picture': user_data.get('picture', {}).get('data', {}).get('url')
            }
            
            return {
                'success': True,
                'user_info': user_info
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def validate_password_strength(self, password):
        """Validate password strength"""
        errors = []
        
        if len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        
        if not any(c.isupper() for c in password):
            errors.append('Password must contain at least one uppercase letter')
        
        if not any(c.islower() for c in password):
            errors.append('Password must contain at least one lowercase letter')
        
        if not any(c.isdigit() for c in password):
            errors.append('Password must contain at least one number')
        
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in password):
            errors.append('Password must contain at least one special character')
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def validate_email(self, email):
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def require_auth(self, f):
        """Decorator to require authentication"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = None
            
            # Get token from Authorization header
            if 'Authorization' in request.headers:
                auth_header = request.headers['Authorization']
                try:
                    token = auth_header.split(' ')[1]  # Bearer <token>
                except IndexError:
                    return jsonify({'error': 'Invalid authorization header format'}), 401
            
            if not token:
                return jsonify({'error': 'Authentication token is missing'}), 401
            
            # Verify token
            result = self.verify_token(token)
            if not result['success']:
                return jsonify({'error': result['error']}), 401
            
            # Add user info to request context
            request.current_user = result['payload']
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    def require_admin(self, f):
        """Decorator to require admin role"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = None
            
            # Get token from Authorization header
            if 'Authorization' in request.headers:
                auth_header = request.headers['Authorization']
                try:
                    token = auth_header.split(' ')[1]  # Bearer <token>
                except IndexError:
                    return jsonify({'error': 'Invalid authorization header format'}), 401
            
            if not token:
                return jsonify({'error': 'Authentication token is missing'}), 401
            
            # Verify token
            result = self.verify_token(token)
            if not result['success']:
                return jsonify({'error': result['error']}), 401
            
            # Add user info to request context
            request.current_user = result['payload']
            
            # Check admin role
            if request.current_user.get('role') != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    def get_user_from_token(self, token):
        """Extract user information from token"""
        result = self.verify_token(token)
        if result['success']:
            return result['payload']
        return None
    
    def refresh_token(self, token):
        """Refresh an existing token"""
        result = self.verify_token(token)
        if not result['success']:
            return result
        
        # Generate new token with same user data
        user_data = result['payload']
        new_token = self.generate_token(user_data)
        
        return {
            'success': True,
            'token': new_token
        }
    
    def generate_api_key(self, user_id):
        """Generate API key for user"""
        # Create a unique API key
        timestamp = str(int(datetime.utcnow().timestamp()))
        random_part = secrets.token_urlsafe(32)
        api_key = f"anuju_{user_id}_{timestamp}_{random_part}"
        
        return api_key
    
    def validate_api_key(self, api_key):
        """Validate API key format"""
        try:
            parts = api_key.split('_')
            if len(parts) >= 4 and parts[0] == 'anuju':
                user_id = parts[1]
                timestamp = parts[2]
                return {
                    'valid': True,
                    'user_id': user_id,
                    'timestamp': timestamp
                }
        except:
            pass
        
        return {
            'valid': False,
            'error': 'Invalid API key format'
        }
    
    def get_auth_config(self):
        """Get authentication configuration for frontend"""
        return {
            'google_oauth': {
                'enabled': bool(self.google_client_id),
                'client_id': self.google_client_id
            },
            'facebook_oauth': {
                'enabled': bool(self.facebook_app_id),
                'app_id': self.facebook_app_id
            },
            'password_requirements': {
                'min_length': 8,
                'require_uppercase': True,
                'require_lowercase': True,
                'require_numbers': True,
                'require_special_chars': True
            },
            'token_expiry_hours': self.token_expiry_hours
        }

