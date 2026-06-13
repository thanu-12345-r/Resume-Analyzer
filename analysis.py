import io
import json
import logging
import os
from datetime import datetime
from sqlalchemy import func
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import ResumeAnalysis
from database import db
from services.text_extraction import extract_text_from_pdf
from services.analysis_engine import analyze_resume_text, compare_resumes
from utils import allowed_file, generate_pdf_report, generate_excel_report

analysis_bp = Blueprint('analysis', __name__, template_folder='templates')
logger = logging.getLogger(__name__)


@analysis_bp.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('analysis.dashboard'))
    return render_template('index.html')


@analysis_bp.route('/dashboard')
@login_required
def dashboard():
    analyses = ResumeAnalysis.query.filter_by(user_id=current_user.id).order_by(ResumeAnalysis.analysis_date.desc()).limit(5).all()
    total = ResumeAnalysis.query.filter_by(user_id=current_user.id).count()
    average_score = int(db.session.query(func.avg(ResumeAnalysis.ats_score)).filter(ResumeAnalysis.user_id == current_user.id).scalar() or 0)
    highest_match = int(db.session.query(func.max(ResumeAnalysis.match_percent)).filter(ResumeAnalysis.user_id == current_user.id).scalar() or 0)
    latest_analysis = analyses[0] if analyses else None
    missing_skills = latest_analysis.json_list('missing_skills') if latest_analysis else []
    suggested_skills = latest_analysis.json_list('recommended_skills') if latest_analysis else []

    return render_template(
        'dashboard.html',
        analyses=analyses,
        total=total,
        average_score=average_score,
        latest_analysis=latest_analysis,
        highest_match=highest_match,
        missing_skills=missing_skills,
        suggested_skills=suggested_skills
    )


@analysis_bp.route('/analyze', methods=['GET', 'POST'])
@login_required
def analyze():
    if request.method == 'POST':
        file = request.files.get('resume')
        job_description = request.form.get('jd', '').strip()
        job_title = request.form.get('job_title', '').strip() or 'Job Description'

        if not file or file.filename == '':
            flash('Please upload a resume PDF before analysis.', 'danger')
            return redirect(url_for('analysis.analyze'))

        if not allowed_file(file.filename):
            flash('Unsupported file type. Only PDF is allowed.', 'danger')
            return redirect(url_for('analysis.analyze'))

        if not job_description:
            flash('Please enter a job description to compare against.', 'danger')
            return redirect(url_for('analysis.analyze'))

        try:
            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)
            filename = secure_filename(file.filename)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)

            resume_text = extract_text_from_pdf(filepath)
            analysis_data = analyze_resume_text(resume_text, job_description)
            analysis_data['resume_name'] = filename
            analysis_data['job_title'] = job_title
            analysis_data['analysis_date'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M')

            record = ResumeAnalysis(
                user_id=current_user.id,
                resume_name=filename,
                job_title=job_title,
                ats_score=analysis_data['ats_score'],
                match_percent=analysis_data['match_percent'],
                resume_strength=analysis_data['resume_strength'],
                resume_quality=analysis_data['resume_quality'],
                completeness=analysis_data['completeness'],
                job_role_prediction=analysis_data['job_role_prediction'],
                experience_level=analysis_data['experience_level'],
                education=json.dumps(analysis_data['education']),
                certifications=json.dumps(analysis_data['certifications']),
                projects=json.dumps(analysis_data['projects']),
                contact_name=analysis_data['contact_info'].get('name'),
                contact_email=analysis_data['contact_info'].get('email'),
                contact_phone=analysis_data['contact_info'].get('phone'),
                linkedin=analysis_data['contact_info'].get('linkedin'),
                github=analysis_data['contact_info'].get('github'),
                summary=analysis_data['summary'],
                matched_skills=json.dumps(analysis_data['matched_skills']),
                missing_skills=json.dumps(analysis_data['missing_skills']),
                recommended_skills=json.dumps(analysis_data['recommended_skills']),
                tech_skills=json.dumps(analysis_data['tech_skills']),
                soft_skills=json.dumps(analysis_data['soft_skills']),
                keyword_frequency=json.dumps(analysis_data['keyword_frequency']),
                skill_gap=json.dumps(analysis_data['skill_gap'])
            )

            db.session.add(record)
            db.session.commit()

            return render_template('result.html', analysis=analysis_data, record=record)

        except Exception as exc:
            logger.exception('Error during resume analysis')
            flash('Unable to process the resume. Please verify the PDF and try again.', 'danger')
            return redirect(url_for('analysis.analyze'))

    return render_template('analyze.html')


@analysis_bp.route('/history')
@login_required
def history():
    search_value = request.args.get('search', '').strip().lower()
    query = ResumeAnalysis.query.filter_by(user_id=current_user.id)
    if search_value:
        query = query.filter(ResumeAnalysis.resume_name.ilike(f'%{search_value}%'))
    analyses = query.order_by(ResumeAnalysis.analysis_date.desc()).all()
    return render_template('history.html', analyses=analyses, search_value=search_value)


@analysis_bp.route('/compare', methods=['GET', 'POST'])
@login_required
def compare():
    selected_ids = request.values.getlist('analysis_ids')
    analyses = []
    comparison = {}

    if selected_ids:
        analyses = ResumeAnalysis.query.filter(ResumeAnalysis.id.in_(selected_ids), ResumeAnalysis.user_id == current_user.id).all()
        comparison = compare_resumes([
            {
                'resume_name': item.resume_name,
                'ats_score': item.ats_score,
                'match_percent': item.match_percent,
                'resume_quality': item.resume_quality,
                'matched_skills': item.json_list('matched_skills'),
                'missing_skills': item.json_list('missing_skills')
            }
            for item in analyses
        ])

    all_analyses = ResumeAnalysis.query.filter_by(user_id=current_user.id).order_by(ResumeAnalysis.analysis_date.desc()).all()
    return render_template('compare.html', analyses=all_analyses, comparison=comparison, selected_ids=selected_ids)


@analysis_bp.route('/download_pdf/<int:analysis_id>')
@login_required
def download_pdf(analysis_id):
    analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first_or_404()
    analysis_data = {
        'resume_name': analysis.resume_name,
        'job_title': analysis.job_title,
        'analysis_date': analysis.pretty_date(),
        'ats_score': analysis.ats_score,
        'match_percent': analysis.match_percent,
        'resume_strength': analysis.resume_strength,
        'resume_quality': analysis.resume_quality,
        'completeness': analysis.completeness,
        'job_role_prediction': analysis.job_role_prediction,
        'experience_level': analysis.experience_level,
        'summary': analysis.summary,
        'matched_skills': analysis.json_list('matched_skills'),
        'missing_skills': analysis.json_list('missing_skills'),
        'recommended_skills': analysis.json_list('recommended_skills'),
        'tech_skills': analysis.json_list('tech_skills'),
        'soft_skills': analysis.json_list('soft_skills'),
        'education': analysis.json_list('education'),
        'certifications': analysis.json_list('certifications'),
        'projects': analysis.json_list('projects')
    }
    pdf_bytes = generate_pdf_report(f'resume-analysis-{analysis.id}.pdf', analysis_data)
    return send_file(io.BytesIO(pdf_bytes), mimetype='application/pdf', as_attachment=True, download_name=f'{analysis.resume_name}-analysis.pdf')


@analysis_bp.route('/download_excel/<int:analysis_id>')
@login_required
def download_excel(analysis_id):
    analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first_or_404()
    analysis_data = {
        'resume_name': analysis.resume_name,
        'job_title': analysis.job_title,
        'analysis_date': analysis.pretty_date(),
        'ats_score': analysis.ats_score,
        'match_percent': analysis.match_percent,
        'resume_strength': analysis.resume_strength,
        'resume_quality': analysis.resume_quality,
        'completeness': analysis.completeness,
        'job_role_prediction': analysis.job_role_prediction,
        'experience_level': analysis.experience_level,
        'contact_name': analysis.contact_name,
        'contact_email': analysis.contact_email,
        'contact_phone': analysis.contact_phone,
        'linkedin': analysis.linkedin,
        'github': analysis.github,
        'summary': analysis.summary
    }
    excel_bytes = generate_excel_report(f'resume-analysis-{analysis.id}.xlsx', analysis_data)
    return send_file(io.BytesIO(excel_bytes), mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', as_attachment=True, download_name=f'{analysis.resume_name}-analysis.xlsx')


@analysis_bp.route('/delete/<int:analysis_id>', methods=['POST'])
@login_required
def delete_analysis(analysis_id):
    """Delete a resume analysis record belonging to the current user."""
    try:
        analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
        if not analysis:
            return {'success': False, 'message': 'Analysis not found.'}, 404

        db.session.delete(analysis)
        db.session.commit()
        
        flash('Analysis deleted successfully.', 'success')
        return {'success': True, 'message': 'Analysis deleted successfully.'}
    
    except Exception as exc:
        logger.exception(f'Error deleting analysis {analysis_id}')
        return {'success': False, 'message': 'Failed to delete analysis. Please try again.'}, 500
