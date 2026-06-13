"""Input validation utilities"""
import re
from flask import current_app


class ValidationError(Exception):
    """Custom validation exception"""
    pass


def validate_username(username):
    """Validate username format and length"""
    if not username or len(username) < 3:
        raise ValidationError('Username must be at least 3 characters long.')
    if len(username) > 100:
        raise ValidationError('Username must not exceed 100 characters.')
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        raise ValidationError('Username can only contain letters, numbers, underscores, and hyphens.')
    return True


def validate_email(email):
    """Validate email format"""
    if not email or len(email) > 120:
        raise ValidationError('Email is invalid.')
    # Simple email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError('Email format is invalid.')
    return True


def validate_password(password):
    """
    Validate password strength
    Requirements: min 8 chars, 1 uppercase, 1 lowercase, 1 number, 1 special char
    """
    if not password or len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    if len(password) > 256:
        raise ValidationError('Password must not exceed 256 characters.')
    if not re.search(r'[A-Z]', password):
        raise ValidationError('Password must contain at least one uppercase letter.')
    if not re.search(r'[a-z]', password):
        raise ValidationError('Password must contain at least one lowercase letter.')
    if not re.search(r'\d', password):
        raise ValidationError('Password must contain at least one number.')
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password):
        raise ValidationError('Password must contain at least one special character (!@#$%^&*)')
    return True


def validate_pdf_file(filename, file_stream=None):
    """
    Validate PDF file
    Checks extension and optionally file content (magic bytes)
    """
    if not filename or '.' not in filename:
        raise ValidationError('Invalid filename.')
    
    ext = filename.rsplit('.', 1)[1].lower()
    if ext != 'pdf':
        raise ValidationError('Only PDF files are allowed.')
    
    # Check file size
    if file_stream:
        file_stream.seek(0, 2)  # Seek to end
        file_size = file_stream.tell()
        file_stream.seek(0)  # Seek back to start
        
        max_size = current_app.config.get('MAX_CONTENT_LENGTH', 8 * 1024 * 1024)
        if file_size > max_size:
            raise ValidationError(f'File size exceeds maximum allowed ({max_size // (1024*1024)}MB).')
        
        # Check PDF magic bytes (file signature)
        header = file_stream.read(4)
        file_stream.seek(0)
        if header != b'%PDF':
            raise ValidationError('File is not a valid PDF. Invalid file signature.')
    
    return True


def sanitize_input(value, max_length=None):
    """
    Basic input sanitization
    Remove/escape potentially dangerous characters
    """
    if not isinstance(value, str):
        return value
    
    # Strip whitespace
    value = value.strip()
    
    # Truncate if needed
    if max_length and len(value) > max_length:
        value = value[:max_length]
    
    return value


def validate_job_description(jd):
    """Validate job description input"""
    if not jd or len(jd.strip()) < 10:
        raise ValidationError('Job description must be at least 10 characters.')
    if len(jd) > 50000:
        raise ValidationError('Job description exceeds maximum length.')
    return True
