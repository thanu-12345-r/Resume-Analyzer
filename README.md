# Resume Analyzer

A professional recruiter-ready Resume Analyzer built with Flask, SQLite, Bootstrap 5, and resume intelligence features.

## Features

- Resume PDF upload and parsing
- Job description input and skill matching
- Weighted ATS score calculation
- Resume strength analysis and resume quality scoring
- Contact extraction (Name, Email, Phone, LinkedIn, GitHub)
- Education, experience, certification, and project detection
- Technical and soft skills categorization
- Keyword frequency analysis
- Recommended and missing skill suggestions
- PDF and Excel report downloads
- Resume analysis history with search and filters
- Resume comparison charts
- User registration, login, and dashboard
- Dark mode, loading animation, and responsive Bootstrap UI

## Setup

1. Create a Python virtual environment and activate it.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.

## Project Structure

- `app.py` - Flask app factory and blueprint registration
- `auth.py` - Authentication views and login/logout
- `analysis.py` - Resume analysis, history, and report endpoints
- `models.py` - SQLAlchemy models for users and analyses
- `services/` - Text extraction and analysis logic
- `templates/` - Bootstrap 5 UI templates
- `static/` - Custom CSS and JavaScript assets
- `resume_analyzer.db` - SQLite database file created automatically

## Notes

- Upload only valid PDF resumes.
- Enter a non-empty job description to generate a full analysis.
- History and comparison are user-specific.
