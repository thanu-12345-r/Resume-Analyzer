"""Authentication routes and logic"""
import logging
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import User
from database import db
from validators import (
    ValidationError, 
    validate_username, 
    validate_email, 
    validate_password,
    sanitize_input
)

auth_bp = Blueprint('auth', __name__, template_folder='templates')
logger = logging.getLogger(__name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('analysis.dashboard'))

    if request.method == 'POST':
        try:
            username = sanitize_input(request.form.get('username', ''), max_length=100)
            email = sanitize_input(request.form.get('email', ''), max_length=120).lower()
            password = request.form.get('password', '')
            confirm = request.form.get('confirm_password', '')

            # Validate inputs
            validate_username(username)
            validate_email(email)
            
            if not password or not confirm:
                raise ValidationError('Please enter a password.')
            
            if password != confirm:
                raise ValidationError('Passwords do not match.')
            
            validate_password(password)

            # Check if user already exists
            existing_user = User.query.filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                if existing_user.username == username:
                    raise ValidationError('This username is already taken.')
                else:
                    raise ValidationError('An account with this email already exists.')

            # Create new user
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password)
            )
            db.session.add(user)
            db.session.commit()

            logger.info(f'New user registered: {username} ({email})')
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))

        except ValidationError as e:
            logger.warning(f'Registration validation error: {str(e)}')
            flash(str(e), 'warning')
            return render_template('register.html')
        except Exception as e:
            logger.error(f'Registration error: {str(e)}', exc_info=True)
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            return render_template('register.html')

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('analysis.dashboard'))

    if request.method == 'POST':
        try:
            email = sanitize_input(request.form.get('email', ''), max_length=120).lower()
            password = request.form.get('password', '')

            if not email or not password:
                raise ValidationError('Please enter both email and password.')

            validate_email(email)

            # Find user and verify password
            user = User.query.filter_by(email=email).first()
            
            if user and check_password_hash(user.password_hash, password):
                login_user(user, remember=request.form.get('remember_me'))
                logger.info(f'User logged in: {user.username}')
                flash(f'Welcome back, {user.username}!', 'success')
                
                # Redirect to next page if specified
                next_page = request.args.get('next')
                if next_page and next_page.startswith('/'):
                    return redirect(next_page)
                return redirect(url_for('analysis.dashboard'))

            # Generic error message (don't reveal if account exists)
            logger.warning(f'Failed login attempt for email: {email}')
            flash('Invalid email or password. Please try again.', 'danger')

        except ValidationError as e:
            logger.warning(f'Login validation error: {str(e)}')
            flash(str(e), 'warning')
        except Exception as e:
            logger.error(f'Login error: {str(e)}', exc_info=True)
            flash('An error occurred during login. Please try again.', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    username = current_user.username
    logout_user()
    logger.info(f'User logged out: {username}')
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))

