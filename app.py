# app.py
from flask import Flask, render_template, request, jsonify
import re
import json
from datetime import datetime
import pdfplumber
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB limit
ALLOWED_EXTENSIONS = {'pdf'}

# Sample career data with required skills
CAREER_DATA = {
    "Data Scientist": {
        "required_skills": ["Python", "SQL", "Machine Learning", "Statistics", 
                           "Data Visualization", "Deep Learning", "Big Data"]
    },
    "Web Developer": {
        "required_skills": ["HTML", "CSS", "JavaScript", "React", "Node.js", 
                           "API Development", "Git"]
    },
    "UX Designer": {
        "required_skills": ["User Research", "Wireframing", "Prototyping", 
                           "UI Design", "Figma", "Usability Testing", "Design Systems"]
    },
    "Cloud Engineer": {
        "required_skills": ["AWS", "Azure", "Docker", "Kubernetes", "Networking", 
                           "Security", "CI/CD"]
    }
}

# Sample resources for each career
CAREER_RESOURCES = {
    "Data Scientist": {
        "free": ["Kaggle Learn - Data Science", "Google's Machine Learning Crash Course"],
        "paid": ["Data Science Professional Certificate - Coursera", "AWS Certified Data Analytics"]
    },
    "Web Developer": {
        "free": ["freeCodeCamp Web Development", "The Odin Project"],
        "paid": ["Full Stack Web Developer Bootcamp - Udemy", "Frontend Masters Courses"]
    },
    "UX Designer": {
        "free": ["Google UX Design Professional Certificate (Audit Mode)", "Interaction Design Foundation"],
        "paid": ["UX Design Institute Professional Diploma", "NN/g UX Certification"]
    },
    "Cloud Engineer": {
        "free": ["AWS Free Tier with Training", "Microsoft Learn Azure Fundamentals"],
        "paid": ["AWS Solutions Architect Associate", "Google Cloud Professional Certification"]
    }
}

# Sample tech news
TECH_NEWS = {
    "Data Scientist": [
        "New AutoML tools making machine learning more accessible (Sept 2023)",
        "GPT-4 applications revolutionizing data analysis techniques (Oct 2023)"
    ],
    "Web Developer": [
        "WebAssembly 2.0 bringing near-native performance to web apps (Aug 2023)",
        "React 18 introduces concurrent features for better user experience (Sept 2023)"
    ],
    "UX Designer": [
        "AI-powered design tools automating repetitive tasks (Oct 2023)",
        "Voice user interface design gaining prominence in connected devices (Sept 2023)"
    ],
    "Cloud Engineer": [
        "Multi-cloud strategies becoming standard for enterprise resilience (Oct 2023)",
        "Serverless architectures reducing infrastructure costs by up to 70% (Aug 2023)"
    ]
}

# Sample quizzes
QUIZZES = {
    "Data Scientist": [
        {"question": "Which library is most commonly used for data manipulation in Python?", "options": ["NumPy", "Pandas", "Matplotlib", "Scikit-learn"], "answer": "Pandas"},
        {"question": "What does ROC curve stand for in machine learning?", "options": ["Rate of Change", "Receiver Operating Characteristic", "Range of Criteria", "Regression Output Comparison"], "answer": "Receiver Operating Characteristic"},
        {"question": "Which algorithm is not a supervised learning technique?", "options": ["Linear Regression", "K-Means", "Decision Trees", "SVMs"], "answer": "K-Means"}
    ],
    "Web Developer": [
        {"question": "Which HTML5 tag is used for sidebar content?", "options": ["<sidebar>", "<aside>", "<nav>", "<div>"], "answer": "<aside>"},
        {"question": "What does CSS stand for?", "options": ["Computer Style Sheets", "Creative Style System", "Cascading Style Sheets", "Colorful Style Sheets"], "answer": "Cascading Style Sheets"},
        {"question": "Which JavaScript framework is developed by Google?", "options": ["React", "Vue", "Angular", "Ember"], "answer": "Angular"}
    ],
    "UX Designer": [
        {"question": "What does UX stand for?", "options": ["User Experience", "User Excellence", "Universal Experience", "User Exploration"], "answer": "User Experience"},
        {"question": "Which is not a common UX research method?", "options": ["A/B Testing", "User Interviews", "Database Optimization", "Card Sorting"], "answer": "Database Optimization"},
        {"question": "What is the recommended font size for body text on websites?", "options": ["8-10px", "12-14px", "16-18px", "20-22px"], "answer": "16-18px"}
    ],
    "Cloud Engineer": [
        {"question": "Which service is AWS's object storage solution?", "options": ["EC2", "S3", "Lambda", "RDS"], "answer": "S3"},
        {"question": "What does IaaS stand for in cloud computing?", "options": ["Internet as a Service", "Infrastructure as a Service", "Integration as a Service", "Information as a Service"], "answer": "Infrastructure as a Service"},
        {"question": "Which tool is used for container orchestration?", "options": ["Docker", "Kubernetes", "Terraform", "Ansible"], "answer": "Kubernetes"}
    ]
}

@app.route('/')
def index():
    return render_template('index.html', careers=list(CAREER_DATA.keys()))

@app.route('/analyze', methods=['POST'])
def analyze_skills():
    data = request.get_json()
    
    # Extract input data
    resume_text = data.get('resume', '')
    manual_skills = data.get('skills', [])
    career_goal = data.get('career_goal', '')
    
    # Extract skills from resume text using simple pattern matching
    extracted_skills = extract_skills_from_resume(resume_text)
    
    # Combine extracted skills with manually entered skills
    all_skills = list(set(extracted_skills + manual_skills))
    
    # Get required skills for the career goal
    required_skills = CAREER_DATA.get(career_goal, {}).get('required_skills', [])
    
    # Find matching and missing skills
    matching_skills = [skill for skill in all_skills if skill in required_skills]
    missing_skills = [skill for skill in required_skills if skill not in all_skills]
    
    # Limit missing skills to 4-6 as requested
    if len(missing_skills) > 6:
        missing_skills = missing_skills[:6]
    
    # Calculate match percentage
    match_percent = int((len(matching_skills) / len(required_skills)) * 100) if required_skills else 0
    
    # Generate roadmap based on career goal
    roadmap = generate_roadmap(career_goal)
    
    # Get resources
    resources = CAREER_RESOURCES.get(career_goal, {})
    
    # Get tech news
    news = TECH_NEWS.get(career_goal, [])
    
    # Get quiz
    quiz = QUIZZES.get(career_goal, [])
    
    # Prepare timeline based on missing skills
    timeline = "3-6 months" if len(missing_skills) <= 3 else "6-12 months"
    
    # Prepare response
    response = {
        "extracted_skills": extracted_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "match_percent": match_percent,
        "timeline": timeline,
        "roadmap": roadmap,
        "resources": resources,
        "news": news,
        "quiz": quiz
    }
    
    return jsonify(response)

def extract_skills_from_resume(text):
    # Improved skill extraction: broader list, synonyms, punctuation handling
    common_skills = [
        "Python", "JavaScript", "JS", "Java", "C++", "C#", "Ruby", "PHP", "HTML", "CSS", 
        "SQL", "NoSQL", "React", "React.js", "Angular", "Vue", "Node.js", "Node", "Express", "Django", 
        "Flask", "Machine Learning", "ML", "Deep Learning", "DL", "Data Analysis", "Data Visualization",
        "AWS", "Amazon Web Services", "Azure", "Google Cloud", "GCP", "Docker", "Kubernetes", "Git", "CI/CD",
        "UI Design", "UX Design", "Figma", "Adobe XD", "User Research", "Wireframing",
        "Statistics", "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy"
    ]
    # Normalize text: lowercase, remove punctuation
    import string
    text_clean = text.lower().translate(str.maketrans('', '', string.punctuation))
    found_skills = set()
    for skill in common_skills:
        skill_clean = skill.lower().translate(str.maketrans('', '', string.punctuation))
        if re.search(r'\b' + re.escape(skill_clean) + r'\b', text_clean):
            found_skills.add(skill)
    return list(found_skills)

def generate_roadmap(career_goal):
    # Sample roadmaps for different careers
    roadmaps = {
        "Data Scientist": [
            {"title": "Beginner", "description": "Learn Python basics, statistics fundamentals, and SQL"},
            {"title": "Intermediate", "description": "Study machine learning algorithms, data visualization, and work on Kaggle projects"},
            {"title": "Advanced", "description": "Master deep learning, big data technologies, and deploy ML models to production"}
        ],
        "Web Developer": [
            {"title": "Beginner", "description": "Learn HTML, CSS, JavaScript fundamentals and build simple websites"},
            {"title": "Intermediate", "description": "Study frameworks like React/Node.js, backend development, and APIs"},
            {"title": "Advanced", "description": "Master advanced JavaScript, performance optimization, and full-stack development"}
        ],
        "UX Designer": [
            {"title": "Beginner", "description": "Learn design principles, user research basics, and wireframing"},
            {"title": "Intermediate", "description": "Master prototyping tools, usability testing, and interaction design"},
            {"title": "Advanced", "description": "Develop specialized expertise in accessibility, design systems, and UX strategy"}
        ],
        "Cloud Engineer": [
            {"title": "Beginner", "description": "Learn cloud fundamentals, basic networking, and a programming language"},
            {"title": "Intermediate", "description": "Study specific cloud platforms, containers, and infrastructure as code"},
            {"title": "Advanced", "description": "Master advanced security, multi-cloud architectures, and DevOps practices"}
        ]
    }
    
    return roadmaps.get(career_goal, [])

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    if 'resume_file' not in request.files:
        return jsonify({'error': 'No file part', 'resume_text': '', 'extracted_skills': []}), 400
    file = request.files['resume_file']
    if file.filename == '':
        return jsonify({'error': 'No selected file', 'resume_text': '', 'extracted_skills': []}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(filepath)
        # Extract text from PDF
        try:
            with pdfplumber.open(filepath) as pdf:
                text = ''
                for page in pdf.pages:
                    page_text = page.extract_text() or ''
                    text += page_text
            if not text.strip():
                os.remove(filepath)
                return jsonify({'error': 'No text could be extracted from PDF. Is it scanned or encrypted?', 'resume_text': '', 'extracted_skills': []}), 400
        except Exception as e:
            os.remove(filepath)
            return jsonify({'error': f'Failed to extract text: {str(e)}', 'resume_text': '', 'extracted_skills': []}), 500
        os.remove(filepath)
        # Extract skills directly here
        extracted_skills = extract_skills_from_resume(text)
        response = {'resume_text': text, 'extracted_skills': extracted_skills}
        if not extracted_skills:
            response['warning'] = 'No skills found in resume.'
        return jsonify(response)
    else:
        return jsonify({'error': 'Invalid file type', 'resume_text': '', 'extracted_skills': []}), 400

if __name__ == '__main__':
    app.run(debug=True)