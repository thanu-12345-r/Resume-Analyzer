"""Constants and configuration for resume analysis engine"""

# Experience level thresholds
EXPERIENCED_YEARS = 5
INTERMEDIATE_YEARS = 2
FRESHER_KEYWORDS = ['fresher', 'entry level', 'intern', 'new graduate']

# Skill weights for ATS scoring
SKILL_WEIGHTS = {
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

# Role matching scores
ROLE_MATCH_PRIMARY_WEIGHT = 3
ROLE_MATCH_SECONDARY_WEIGHT = 2
ROLE_MATCH_PROJECT_WEIGHT = 2

# ATS scoring thresholds
MAX_ATS_SCORE = 100
ATS_BONUS_PER_MATCHED_SKILL = 1

# Resume strength ratings
STRENGTH_EXCELLENT = 'Excellent Match'
STRENGTH_GOOD = 'Good Match'
STRENGTH_AVERAGE = 'Average Match'
STRENGTH_POOR = 'Needs Improvement'

STRENGTH_EXCELLENT_THRESHOLD = 85
STRENGTH_GOOD_THRESHOLD = 70
STRENGTH_AVERAGE_THRESHOLD = 50

# Resume quality score adjustments
QUALITY_COMPLETE_BONUS = 10
QUALITY_PARTIAL_BONUS = 5
QUALITY_EXPERIENCE_BONUS = 5

# Completeness thresholds
COMPLETENESS_COMPLETE_SECTIONS = 5
COMPLETENESS_PARTIAL_SECTIONS = 3

# Keywords lists
TECH_SKILLS = [
    'python', 'java', 'javascript', 'html', 'css', 'sql', 'flask', 'django',
    'react', 'vue', 'angular', 'node', 'express', 'pandas', 'numpy',
    'scikit-learn', 'tensorflow', 'keras', 'docker', 'kubernetes', 'aws',
    'azure', 'gcp', 'mysql', 'postgresql', 'mongodb', 'git', 'linux',
    'c++', 'c#', '.net', 'kotlin', 'swift', 'go', 'rust', 'scala',
    'elasticsearch', 'kafka', 'rabbitmq', 'redis', 'nginx', 'apache'
]

SOFT_SKILLS = [
    'communication', 'teamwork', 'leadership', 'problem solving',
    'adaptability', 'time management', 'creativity', 'critical thinking',
    'organization', 'collaboration', 'attention to detail', 'presentation',
    'decision making', 'interpersonal', 'negotiation', 'conflict resolution',
    'mentoring', 'strategic thinking', 'analytical', 'innovative'
]

ROLE_KEYWORDS = {
    'Python Developer': ['python', 'django', 'flask', 'api', 'automation', 'backend'],
    'Data Analyst': ['data analysis', 'pandas', 'numpy', 'sql', 'visualization', 'excel'],
    'Frontend Developer': ['html', 'css', 'javascript', 'react', 'vue', 'ui/ux'],
    'Backend Developer': ['python', 'java', 'node', 'express', 'database', 'api'],
    'Machine Learning Engineer': ['machine learning', 'tensorflow', 'keras', 'scikit-learn', 'model', 'ai'],
    'Full Stack Developer': ['react', 'node', 'django', 'flask', 'database', 'devops'],
    'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'ci/cd', 'jenkins', 'terraform'],
    'Data Engineer': ['sql', 'spark', 'hadoop', 'etl', 'data pipeline', 'big data']
}

EDUCATION_KEYWORDS = [
    'bachelor', 'master', 'mba', 'phd', 'degree', 'bs', 'ms', 'b.sc', 'm.sc',
    'bachelor of technology', 'b.tech', 'b.e.', 'm.tech', 'm.e.', 'diploma',
    'associate', 'certificate', 'bootcamp'
]

CERTIFICATION_KEYWORDS = [
    'certified', 'certificate', 'professional', 'oracle', 'aws certified',
    'google certified', 'microsoft certified', 'pmp', 'scrum master', 'cissp',
    'accp', 'itil', 'azure certified'
]

PROJECT_KEYWORDS = [
    'project', 'research', 'capstone', 'implementation', 'development',
    'built', 'created', 'developed', 'designed', 'architected'
]

# Contact information regex patterns
CONTACT_PATTERNS = {
    'email': r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
    'phone': r'(\+?\d[\d\s\-()]{7,}\d)',
    'linkedin': r'((?:https?://)?(?:www\.)?linkedin\.com/(?:in|pub|company|school|jobs)/[A-Za-z0-9\-._/%]+)',
    'github': r'((?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-._/%]+)'
}

# Learning suggestions for missing skills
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
    'git': 'Use branching, merge workflows, and version control best practices.',
    'java': 'Write object-oriented code with proper design patterns and frameworks.',
    'devops': 'Automate CI/CD pipelines and infrastructure management.',
    'nodejs': 'Build scalable backend services with async/await patterns.',
}

# Stopwords for keyword frequency analysis
STOPWORDS = {
    'the', 'and', 'or', 'to', 'for', 'with', 'in', 'on', 'as', 'by',
    'of', 'a', 'an', 'from', 'that', 'this', 'it', 'is', 'are', 'was',
    'were', 'be', 'have', 'has', 'will', 'can', 'may', 'should', 'could',
    'would', 'must', 'do', 'does', 'did', 'been', 'being', 'have', 'having',
    'at', 'you', 'me', 'we', 'they', 'them', 'their', 'these', 'those'
}

# Maximum items for keyword frequency analysis
MAX_KEYWORDS = 12

# Limits for various fields
MAX_SUMMARY_LENGTH = 600
MAX_PROJECTS_EXTRACTED = 6

# Confidence thresholds
MIN_NAME_LENGTH = 2
MAX_NAME_LENGTH = 4  # For first name + last name parsing
