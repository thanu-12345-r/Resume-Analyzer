"""Utility functions for the application"""
import io
import json
import logging
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
import pandas as pd
from werkzeug.utils import secure_filename
from flask import current_app
from validators import sanitize_input

logger = logging.getLogger(__name__)


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_EXTENSIONS', {'pdf'})


def save_resume_file(file_storage, upload_folder: str) -> str:
    """Save uploaded file securely"""
    filename = secure_filename(file_storage.filename)
    file_path = f'{upload_folder}/{filename}'
    file_storage.save(file_path)
    logger.info(f'Resume file saved: {filename}')
    return file_path


def generate_pdf_report(report_name: str, analysis: dict) -> bytes:
    """Generate comprehensive PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter,
        rightMargin=40, 
        leftMargin=40, 
        topMargin=40, 
        bottomMargin=40
    )
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle', 
        fontSize=20, 
        leading=24, 
        spaceAfter=18,
        textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold'
    )
    header_style = ParagraphStyle(
        'CustomHeader', 
        fontSize=14, 
        leading=18, 
        spaceAfter=12,
        textColor=colors.HexColor('#2563eb'),
        fontName='Helvetica-Bold'
    )
    body_style = ParagraphStyle(
        'CustomBody', 
        fontSize=11, 
        leading=16,
        textColor=colors.HexColor('#0f172a')
    )
    
    # Title
    story.append(Paragraph('Resume Analysis Report', title_style))
    story.append(Spacer(1, 12))
    
    # Metadata
    metadata_data = [
        ['Resume:', analysis.get('resume_name', 'N/A')],
        ['Job Title:', analysis.get('job_title', 'N/A')],
        ['Analysis Date:', analysis.get('analysis_date', '-')],
        ['Strength:', analysis.get('resume_strength', 'N/A')]
    ]
    metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
    metadata_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(metadata_table)
    story.append(Spacer(1, 18))
    
    # Scores section
    story.append(Paragraph('Scores & Metrics', header_style))
    scores_data = [
        ['Metric', 'Value'],
        ['Match Percentage', f"{analysis.get('match_percent', 0)}%"],
        ['ATS Score', f"{analysis.get('ats_score', 0)}%"],
        ['Resume Quality', f"{analysis.get('resume_quality', 0)}%"],
        ['Completeness', analysis.get('completeness', 'N/A')],
        ['Experience Level', analysis.get('experience_level', 'N/A')],
        ['Predicted Role', analysis.get('job_role_prediction', 'N/A')]
    ]
    scores_table = Table(scores_data, colWidths=[3*inch, 3*inch])
    scores_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(scores_table)
    story.append(Spacer(1, 18))
    
    # Summary
    story.append(Paragraph('Summary', header_style))
    story.append(Paragraph(analysis.get('summary', 'No summary available.'), body_style))
    story.append(Spacer(1, 18))
    
    # Skills section
    story.append(Paragraph('Skill Analysis', header_style))
    skills_data = [
        ['Category', 'Count', 'Details'],
        ['Matched Skills', str(len(analysis.get('matched_skills', []))), 
         ', '.join(analysis.get('matched_skills', [])[:5]) + ('...' if len(analysis.get('matched_skills', [])) > 5 else '')],
        ['Missing Skills', str(len(analysis.get('missing_skills', []))), 
         ', '.join(analysis.get('missing_skills', [])[:5]) + ('...' if len(analysis.get('missing_skills', [])) > 5 else '')],
        ['Technical Skills', str(len(analysis.get('tech_skills', []))), 
         ', '.join(analysis.get('tech_skills', [])[:5]) + ('...' if len(analysis.get('tech_skills', [])) > 5 else '')],
        ['Soft Skills', str(len(analysis.get('soft_skills', []))), 
         ', '.join(analysis.get('soft_skills', [])[:5]) + ('...' if len(analysis.get('soft_skills', [])) > 5 else '')]
    ]
    skills_table = Table(skills_data, colWidths=[2*inch, 1*inch, 3*inch])
    skills_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#14b8a6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(skills_table)
    story.append(Spacer(1, 18))
    
    # Contact Information
    if any([analysis.get('contact_name'), analysis.get('contact_email'), analysis.get('contact_phone')]):
        story.append(Paragraph('Contact Information', header_style))
        contact_data = [
            ['Name', analysis.get('contact_name', 'Not found')],
            ['Email', analysis.get('contact_email', 'Not found')],
            ['Phone', analysis.get('contact_phone', 'Not found')],
            ['LinkedIn', analysis.get('linkedin', 'Not found')],
            ['GitHub', analysis.get('github', 'Not found')]
        ]
        contact_table = Table(contact_data, colWidths=[2*inch, 4*inch])
        contact_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(contact_table)
        story.append(Spacer(1, 18))
    
    # Recommendations
    if analysis.get('recommendations'):
        story.append(Paragraph('Recommendations', header_style))
        for idx, rec in enumerate(analysis.get('recommendations', []), 1):
            story.append(Paragraph(f"<b>{idx}.</b> {rec}", body_style))
        story.append(Spacer(1, 18))
    
    doc.build(story)
    buffer.seek(0)
    logger.info(f'PDF report generated: {report_name}')
    return buffer.read()


def generate_excel_report(report_name: str, analysis: dict) -> bytes:
    """Generate comprehensive Excel report"""
    writer_buffer = io.BytesIO()
    
    # Summary sheet
    summary_data = {
        'Field': [
            'Resume Name', 'Job Title', 'Match Percentage', 'ATS Score',
            'Resume Strength', 'Resume Quality', 'Completeness', 'Predicted Role',
            'Experience Level', 'Contact Name', 'Email', 'Phone', 'LinkedIn', 'GitHub',
            'Summary'
        ],
        'Value': [
            analysis.get('resume_name', ''), 
            analysis.get('job_title', ''),
            f"{analysis.get('match_percent', 0)}%", 
            f"{analysis.get('ats_score', 0)}%",
            analysis.get('resume_strength', ''), 
            f"{analysis.get('resume_quality', 0)}%",
            analysis.get('completeness', ''), 
            analysis.get('job_role_prediction', ''),
            analysis.get('experience_level', ''), 
            analysis.get('contact_name', ''),
            analysis.get('contact_email', ''), 
            analysis.get('contact_phone', ''),
            analysis.get('linkedin', ''), 
            analysis.get('github', ''), 
            analysis.get('summary', '')
        ]
    }
    
    # Skills sheet
    skills_data = {
        'Skill Type': (
            ['Matched Skills'] * len(analysis.get('matched_skills', [])) +
            ['Missing Skills'] * len(analysis.get('missing_skills', [])) +
            ['Tech Skills'] * len(analysis.get('tech_skills', [])) +
            ['Soft Skills'] * len(analysis.get('soft_skills', []))
        ),
        'Skill': (
            analysis.get('matched_skills', []) +
            analysis.get('missing_skills', []) +
            analysis.get('tech_skills', []) +
            analysis.get('soft_skills', [])
        )
    }
    
    # Write sheets
    with pd.ExcelWriter(writer_buffer, engine='openpyxl') as writer:
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
        pd.DataFrame(skills_data).to_excel(writer, sheet_name='Skills', index=False)
        
        # Education sheet
        if analysis.get('education'):
            edu_df = pd.DataFrame({'Education': analysis.get('education', [])})
            edu_df.to_excel(writer, sheet_name='Education', index=False)
        
        # Projects sheet
        if analysis.get('projects'):
            proj_df = pd.DataFrame({'Projects': analysis.get('projects', [])})
            proj_df.to_excel(writer, sheet_name='Projects', index=False)
    
    writer_buffer.seek(0)
    logger.info(f'Excel report generated: {report_name}')
    return writer_buffer.read()


def paginate_query(query, page=1, per_page=20):
    """Paginate database query"""
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        'items': items,
        'total': total,
        'pages': (total + per_page - 1) // per_page,
        'current_page': page
    }

    return writer_buffer.read()
