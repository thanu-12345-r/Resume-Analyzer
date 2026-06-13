import json
import math
import re
from collections import Counter

TECH_SKILLS = [
    'python', 'java', 'javascript', 'html', 'css', 'sql', 'flask', 'django',
    'react', 'vue', 'angular', 'node', 'express', 'pandas', 'numpy',
    'scikit-learn', 'tensorflow', 'keras', 'docker', 'kubernetes', 'aws',
    'azure', 'gcp', 'mysql', 'postgresql', 'mongodb', 'git', 'linux'
]

SOFT_SKILLS = [
    'communication', 'teamwork', 'leadership', 'problem solving',
    'adaptability', 'time management', 'creativity', 'critical thinking',
    'organization', 'collaboration', 'attention to detail', 'presentation',
    'decision making', 'interpersonal'
]

ROLE_KEYWORDS = {
    'Python Developer': ['python', 'django', 'flask', 'api', 'automation'],
    'Data Analyst': ['data analysis', 'pandas', 'numpy', 'sql', 'visualization'],
    'Frontend Developer': ['html', 'css', 'javascript', 'react', 'vue'],
    'Backend Developer': ['python', 'java', 'node', 'express', 'database'],
    'Machine Learning Engineer': ['machine learning', 'tensorflow', 'keras', 'scikit-learn', 'model'],
    'Full Stack Developer': ['react', 'node', 'django', 'flask', 'database']
}

EDUCATION_KEYWORDS = [
    'bachelor', 'master', 'mba', 'phd', 'degree', 'bs', 'ms', 'b.sc', 'm.sc',
    'bachelor of technology', 'b.tech', 'b.e.', 'm.tech', 'm.e.', 'diploma'
]

CERTIFICATION_KEYWORDS = [
    'certified', 'certificate', 'professional', 'oracle', 'aws certified',
    'google certified', 'microsoft certified', 'pmp', 'scrum master'
]

PROJECT_KEYWORDS = [
    'project', 'research', 'capstone', 'implementation', 'development']

CONTACT_PATTERNS = {
    'email': r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
    'phone': r'(\+?\d[\d\s\-()]{7,}\d)',
    'linkedin': r'((?:https?://)?(?:www\.)?linkedin\.com/(?:in|pub|company|school|jobs)/[A-Za-z0-9\-._/%]+)',
    'github': r'((?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-._/%]+)'
}

LEARNING_SUGGESTIONS = {
    'python': 'Build automation scripts and practical applications using Python libraries.',
    'sql': 'Practice query writing, joins, and database modeling across real datasets.',
    'aws': 'Complete cloud labs and deploy a sample service using AWS fundamentals.',
    'react': 'Create interactive UI components and reusable logic with React hooks.',
    'django': 'Build a CRUD web app and integrate API endpoints with Django.',
    'flask': 'Create a REST API and deploy it as a microservice.',
    'javascript': 'Use modern JavaScript and browser APIs to build polished web experiences.',
    'machine learning': 'Complete a hands-on model training project and evaluate results.',
    'data analysis': 'Analyze real-world data with pandas and create actionable visualizations.',
    'docker': 'Containerize applications to make deployment and development repeatable.',
    'kubernetes': 'Practice deploying containerized apps to a managed Kubernetes cluster.',
    'git': 'Use branching, merge workflows, and version control best practices.'
}

STOPWORDS = {
    'the', 'and', 'or', 'to', 'for', 'with', 'in', 'on', 'as', 'by',
    'of', 'a', 'an', 'from', 'that', 'this', 'it', 'is', 'are', 'was',
    'were', 'be', 'have', 'has', 'will', 'can', 'may', 'should'
}

WEIGHTED_SKILLS = {
    'python': 2,
    'machine learning': 2,
    'data analysis': 2,
    'aws': 2,
    'sql': 2,
    'django': 2,
    'flask': 2,
    'react': 2,
    'javascript': 2,
    'html': 1,
    'css': 1,
    'git': 1,
    'docker': 1,
    'kubernetes': 1
}


def clean_text(text: str) -> str:
    normalized = re.sub(r'\s+', ' ', text or '').strip().lower()
    return normalized


def extract_resume_summary(text: str) -> str:
    text = clean_text(text)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    if not sentences:
        return ''
    top = ' '.join(sentences[:2])
    return top[:600] if len(top) > 600 else top


def find_keywords(text: str, keyword_list: list[str]) -> list[str]:
    text = clean_text(text)
    found = set()
    for keyword in keyword_list:
        if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', text):
            found.add(keyword)
    return sorted(found)


def extract_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        if len(line.split()) in range(2, 5) and re.match(r'^[A-Z][a-z]+(?: [A-Z][a-z]+)+$', line):
            if not re.search(r'\b(resume|cv|summary|profile|experience|contact|objective)\b', line, re.IGNORECASE):
                return line

    candidate = re.search(r'name[:\s]+([A-Z][A-Za-z\-\. ]{1,80})', text)
    if candidate:
        name = candidate.group(1).strip()
        if len(name.split()) >= 2:
            return name

    email_match = re.search(CONTACT_PATTERNS['email'], text)
    if email_match:
        prefix = email_match.group(1).split('@')[0]
        parts = re.split(r'[\._]+', prefix)
        if len(parts) >= 2:
            return ' '.join(part.capitalize() for part in parts if part)
        return prefix.capitalize()

    return ''


def normalize_profile_url(url: str) -> str:
    if not url:
        return ''
    if not url.startswith('http'):
        return f'https://{url}'
    return url


def extract_contact_info(text: str) -> dict:
    payload = {'name': '', 'email': '', 'phone': '', 'linkedin': '', 'github': ''}
    normalized = text.replace('\n', ' ').replace('\r', ' ')
    for key, pattern in CONTACT_PATTERNS.items():
        match = re.search(pattern, normalized, re.IGNORECASE)
        if match:
            payload[key] = normalize_profile_url(match.group(1).strip()) if key in ['linkedin', 'github'] else match.group(1).strip()

    if not payload['linkedin']:
        linkedin_match = re.search(r'((?:https?://)?(?:www\.)?linkedin\.com/[A-Za-z0-9\-._/%]+)', normalized, re.IGNORECASE)
        if linkedin_match:
            payload['linkedin'] = normalize_profile_url(linkedin_match.group(1).strip())

    if not payload['github']:
        github_match = re.search(r'((?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-._/%]+)', normalized, re.IGNORECASE)
        if github_match:
            payload['github'] = normalize_profile_url(github_match.group(1).strip())

    extracted_name = extract_name(text)
    payload['name'] = extracted_name or payload['name']

    return payload


def detect_education(text: str) -> list[str]:
    text = clean_text(text)
    degrees = []
    for keyword in EDUCATION_KEYWORDS:
        if keyword in text and keyword not in degrees:
            degrees.append(keyword.title())
    return degrees


def detect_certifications(text: str) -> list[str]:
    text = clean_text(text)
    certifications = []
    for keyword in CERTIFICATION_KEYWORDS:
        if keyword in text and keyword not in certifications:
            certifications.append(keyword.title())
    return certifications


def detect_projects(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    projects = []
    for line in lines:
        if any(keyword in line.lower() for keyword in PROJECT_KEYWORDS) and len(line.split()) > 3:
            projects.append(line)
    return projects[:6]


def detect_experience_level(text: str) -> str:
    normalized = clean_text(text)
    if re.search(r'(\b(\d+|one|two|three|four|five|six|seven|eight|nine)\+? years?\b)', normalized):
        years = re.search(r'(\d+|one|two|three|four|five|six|seven|eight|nine)\+? years?', normalized)
        if years:
            value = years.group(1)
            try:
                count = int(re.sub(r'\D', '', value) or 0)
            except ValueError:
                count = 0
            if count >= 5:
                return 'Experienced'
            if count >= 2:
                return 'Intermediate'
    if 'fresher' in normalized or 'entry level' in normalized or 'intern' in normalized:
        return 'Fresher'
    return 'Intermediate'


def category_skills(skill_list: list[str]) -> tuple[list[str], list[str]]:
    tech = [skill for skill in skill_list if skill.lower() in TECH_SKILLS]
    soft = [skill for skill in skill_list if skill.lower() in SOFT_SKILLS]
    return sorted(set(tech)), sorted(set(soft))


def keyword_frequency(text: str, limit=12) -> list[dict[str, int]]:
    normalized = clean_text(text)
    tokens = re.findall(r'\b[a-z]{2,}\b', normalized)
    tokens = [token for token in tokens if token not in STOPWORDS]
    counts = Counter(tokens)
    return [{'keyword': word, 'count': count} for word, count in counts.most_common(limit)]


def compare_required_skills(jd_text: str) -> list[str]:
    return find_keywords(jd_text, TECH_SKILLS + SOFT_SKILLS)


def job_role_prediction(skills: list[str], jd_text: str, projects: list[str]) -> str:
    scores = {}
    skill_text = ' '.join(skills).lower()
    project_text = ' '.join(projects).lower()
    for role, keywords in ROLE_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            target = keyword.lower()
            if target in skill_text:
                score += 3
            if target in jd_text:
                score += 2
            if target in project_text:
                score += 2
        if role.lower() in skill_text or role.lower() in jd_text:
            score += 2
        scores[role] = score

    predicted = max(scores, key=scores.get)
    if scores[predicted] > 0:
        return predicted
    if 'data' in jd_text or 'analysis' in jd_text:
        return 'Data Analyst'
    if 'web' in jd_text or 'frontend' in jd_text or 'backend' in jd_text:
        return 'Full Stack Developer'
    return 'Technical Specialist'


def recommend_learning_suggestions(missing_skills: list[str]) -> list[str]:
    suggestions = []
    for skill in sorted(set(missing_skills), key=str.lower):
        message = LEARNING_SUGGESTIONS.get(skill.lower(), f'Practice hands-on projects and courses for {skill.title()}.')
        suggestions.append(f'{skill.title()}: {message}')
    return suggestions


def build_recommendations(summary: str, contact_info: dict, missing_sections: list[str], experience_level: str, missing_skills: list[str], quality: int) -> list[str]:
    recommendations = []
    if not summary:
        recommendations.append('Add a concise resume summary or professional profile at the top.')
    if not contact_info.get('name'):
        recommendations.append('Show your full name prominently in the header.')
    if not any([contact_info.get('email'), contact_info.get('phone'), contact_info.get('linkedin'), contact_info.get('github')]):
        recommendations.append('Include at least one contact method and profile link.')
    if missing_sections:
        recommendations.append(f'Fill in missing sections: {", ".join(missing_sections)}.')
    if experience_level == 'Fresher':
        recommendations.append('Highlight internships and project achievements to strengthen early-career impact.')
    if missing_skills:
        recommendations.append('Align resume skills with the job description by adding relevant technical terms.')
    if quality < 60:
        recommendations.append('Use metrics, achievements, and keywords to improve overall resume strength.')
    return recommendations


def weighted_ats_score(matched: list[str], required: list[str], text: str) -> int:
    if not required:
        return 0
    weight_sum = 0
    current = 0
    for skill in required:
        weight = WEIGHTED_SKILLS.get(skill.lower(), 1)
        weight_sum += weight
        if skill in matched:
            current += weight
    ratio = current / weight_sum if weight_sum else 0
    base = int(ratio * 100)
    bonus = min(len(matched), len(required)) * 1
    score = min(100, base + bonus)
    return score


def resume_strength(match_percent: int) -> str:
    if match_percent >= 85:
        return 'Excellent Match'
    if match_percent >= 70:
        return 'Good Match'
    if match_percent >= 50:
        return 'Average Match'
    return 'Needs Improvement'


def completeness_label(sections: dict) -> str:
    score = sum(1 for section in sections.values() if section)
    if score >= 5:
        return 'Complete'
    if score >= 3:
        return 'Partial'
    return 'Incomplete'


def resume_quality_score(match_percent: int, completeness: str, experience_level: str) -> int:
    score = match_percent
    if completeness == 'Complete':
        score += 10
    elif completeness == 'Partial':
        score += 5
    if experience_level == 'Experienced':
        score += 5
    return min(100, score)


def detect_missing_sections(sections: dict) -> list[str]:
    missing = [name for name, present in sections.items() if not present]
    return missing


def analyze_resume_text(resume_text: str, job_description: str) -> dict:
    resume_text = clean_text(resume_text)
    job_description = clean_text(job_description)

    jd_skills = compare_required_skills(job_description)
    found_skills = find_keywords(resume_text, TECH_SKILLS + SOFT_SKILLS)
    matched_skills = [skill for skill in found_skills if skill in jd_skills]
    missing_skills = [skill for skill in jd_skills if skill not in matched_skills]

    tech_skills, soft_skills = category_skills(found_skills)
    contact_info = extract_contact_info(resume_text)
    education = detect_education(resume_text)
    certifications = detect_certifications(resume_text)
    projects = detect_projects(resume_text)
    experience_level = detect_experience_level(resume_text)
    summary = extract_resume_summary(resume_text)
    job_role = job_role_prediction(found_skills, job_description, projects)
    ats = weighted_ats_score(matched_skills, jd_skills, resume_text)
    match_percent = int((len(matched_skills) / len(jd_skills)) * 100) if jd_skills else 0
    strength = resume_strength(match_percent)
    completeness = completeness_label({
        'skills': bool(found_skills),
        'education': bool(education),
        'experience': bool(experience_level),
        'certifications': bool(certifications),
        'projects': bool(projects)
    })
    quality = resume_quality_score(match_percent, completeness, experience_level)
    keywords = keyword_frequency(resume_text)
    missing_sections = detect_missing_sections({
        'Skills': bool(found_skills),
        'Projects': bool(projects),
        'Certifications': bool(certifications),
        'Education': bool(education),
        'Experience': bool(experience_level)
    })
    recommended = sorted(list(set(missing_skills + [keyword['keyword'] for keyword in keywords][:5])))
    skill_gap = {
        'missing': missing_skills,
        'matched': matched_skills,
        'extra': [skill for skill in found_skills if skill not in jd_skills],
        'learning_recommendations': recommend_learning_suggestions(missing_skills)
    }

    recommendations = build_recommendations(summary, contact_info, missing_sections, experience_level, missing_skills, quality)

    return {
        'summary': summary,
        'job_role_prediction': job_role,
        'experience_level': experience_level,
        'education': education,
        'certifications': certifications,
        'projects': projects,
        'contact_info': contact_info,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'recommended_skills': recommended,
        'tech_skills': tech_skills,
        'soft_skills': soft_skills,
        'keyword_frequency': keywords,
        'skill_gap': skill_gap,
        'ats_score': ats,
        'match_percent': match_percent,
        'resume_strength': strength,
        'resume_quality': quality,
        'completeness': completeness,
        'job_description_skills': jd_skills,
        'missing_sections': missing_sections,
        'recommendations': recommendations
    }


def compare_resumes(analyses: list[dict]) -> dict:
    names = [item.get('resume_name', f'Resume {idx + 1}') for idx, item in enumerate(analyses)]
    radar = []
    for item in analyses:
        radar.append({
            'name': item.get('resume_name', ''),
            'scores': [
                item.get('ats_score', 0),
                item.get('match_percent', 0),
                item.get('resume_quality', 0),
                len(item.get('matched_skills', [])),
                len(item.get('missing_skills', []))
            ]
        })
    return {'names': names, 'radar': radar}
