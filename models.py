import json
from datetime import datetime
from flask_login import UserMixin
from database import db


class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
   # created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    analyses = db.relationship('ResumeAnalysis', backref='user', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'


class ResumeAnalysis(db.Model):
    """Resume analysis records"""
    __tablename__ = 'resume_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    resume_name = db.Column(db.String(255), nullable=False, index=True)
    job_title = db.Column(db.String(255), nullable=True, index=True)
    ats_score = db.Column(db.Integer, nullable=False)
    match_percent = db.Column(db.Integer, nullable=False)
    resume_strength = db.Column(db.String(50), nullable=False)
    resume_quality = db.Column(db.Integer, nullable=False)
    completeness = db.Column(db.String(50), nullable=False)
    job_role_prediction = db.Column(db.String(80), nullable=False)
    experience_level = db.Column(db.String(80), nullable=False)
    education = db.Column(db.Text, nullable=True)
    certifications = db.Column(db.Text, nullable=True)
    projects = db.Column(db.Text, nullable=True)
    contact_name = db.Column(db.String(120), nullable=True)
    contact_email = db.Column(db.String(120), nullable=True)
    contact_phone = db.Column(db.String(80), nullable=True)
    linkedin = db.Column(db.String(255), nullable=True)
    github = db.Column(db.String(255), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    matched_skills = db.Column(db.Text, nullable=True)
    missing_skills = db.Column(db.Text, nullable=True)
    recommended_skills = db.Column(db.Text, nullable=True)
    tech_skills = db.Column(db.Text, nullable=True)
    soft_skills = db.Column(db.Text, nullable=True)
    keyword_frequency = db.Column(db.Text, nullable=True)
    skill_gap = db.Column(db.Text, nullable=True)
    analysis_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        db.Index('idx_user_analysis_date', 'user_id', 'analysis_date'),
    )

    def __repr__(self):
        return f'<ResumeAnalysis {self.resume_name} @ {self.analysis_date}>'

    def json_list(self, field_name):
        """Parse JSON field and return list"""
        value = getattr(self, field_name, '[]')
        if value is None:
            return []
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def json_dict(self, field_name):
        """Parse JSON field and return dict"""
        value = getattr(self, field_name, '{}')
        if value is None:
            return {}
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return {}

    def pretty_date(self):
        """Format date for display"""
        return self.analysis_date.strftime('%Y-%m-%d %H:%M') if self.analysis_date else 'N/A'
