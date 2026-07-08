from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
try:
    from utils.pdf_parser import PDFParser
except ModuleNotFoundError:
    from backend.utils.pdf_parser import PDFParser
import json
from dotenv import load_dotenv

load_dotenv()

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(PROJECT_ROOT, 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

pdf_parser = PDFParser()

@app.route('/', methods=['GET'])
def serve_index():
    return app.send_static_file('index.html')

@app.route('/<path:filename>', methods=['GET'])
def serve_static(filename):
    return send_from_directory(FRONTEND_DIR, filename)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "API is running"})

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    """Complete resume analysis"""
    try:
        if 'resume' not in request.files:
            return jsonify({"error": "No resume file provided"}), 400
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Only PDF files are allowed"}), 400
        
        # Extract complete text
        resume_text = pdf_parser.extract_text(file)
        
        if not resume_text.strip():
            return jsonify({"error": "Could not extract text from PDF"}), 400
        
        # Extract all information
        extracted_info = pdf_parser.extract_complete_info(resume_text)
        
        # Calculate ATS score
        ats_score = calculate_ats_score(extracted_info)
        
        # Prepare charts data
        charts_data = prepare_charts_data(extracted_info)
        
        # Prepare response
        response_data = {
            "success": True,
            "analysis": {
                "personal_info": extracted_info["personal_info"],
                "summary": extracted_info["summary"],
                "skills_analysis": extracted_info["skills"],
                "work_experience": extracted_info["experience"],
                "education": extracted_info["education"],
                "projects": extracted_info["projects"],
                "certifications": extracted_info["certifications"],
                "achievements": extracted_info["achievements"],
                "languages": extracted_info["languages"],
                "volunteer": extracted_info["volunteer"],
                "publications": extracted_info["publications"],
                "experience_years": extracted_info["experience_years"],
                "ats_score": ats_score,
                "strengths": generate_strengths(extracted_info),
                "weaknesses": generate_weaknesses(extracted_info),
                "missing_skills": generate_missing_skills(extracted_info["skills"]),
                "career_recommendations": generate_career_recommendations(extracted_info)
            },
            "charts": charts_data,
            "metadata": {
                "word_count": len(resume_text.split()),
                "skills_found": sum(len(skills) for skills in extracted_info["skills"].values()),
                "experience_years": extracted_info["experience_years"],
                "file_name": secure_filename(file.filename)
            }
        }
        
        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

def calculate_ats_score(info):
    """Calculate ATS score based on extracted information"""
    score = 0
    
    # Skills (max 30)
    total_skills = sum(len(skills) for skills in info["skills"].values())
    if total_skills >= 30:
        score += 30
    elif total_skills >= 20:
        score += 25
    elif total_skills >= 10:
        score += 20
    elif total_skills >= 5:
        score += 15
    else:
        score += 10
    
    # Experience (max 25)
    exp_years = info["experience_years"]
    if exp_years >= 10:
        score += 25
    elif exp_years >= 7:
        score += 22
    elif exp_years >= 5:
        score += 20
    elif exp_years >= 3:
        score += 17
    elif exp_years >= 1:
        score += 14
    else:
        score += 10
    
    # Work experience entries (max 15)
    exp_count = len(info["experience"])
    if exp_count >= 4:
        score += 15
    elif exp_count >= 3:
        score += 12
    elif exp_count >= 2:
        score += 10
    elif exp_count >= 1:
        score += 8
    else:
        score += 5
    
    # Education (max 15)
    edu_count = len(info["education"])
    if edu_count >= 2:
        score += 15
    elif edu_count >= 1:
        score += 12
    else:
        score += 8
    
    # Projects (max 10)
    project_count = len(info["projects"])
    if project_count >= 4:
        score += 10
    elif project_count >= 3:
        score += 8
    elif project_count >= 2:
        score += 6
    elif project_count >= 1:
        score += 4
    else:
        score += 2
    
    # Certifications (max 5)
    cert_count = len(info["certifications"])
    if cert_count >= 3:
        score += 5
    elif cert_count >= 2:
        score += 4
    elif cert_count >= 1:
        score += 3
    else:
        score += 1
    
    return min(100, score)

def generate_strengths(info):
    """Generate strengths based on extracted information"""
    strengths = []
    
    # Skills strengths
    tech_skills = info["skills"].get("programming_languages", [])
    if len(tech_skills) >= 5:
        strengths.append(f"Strong technical foundation with expertise in {', '.join(tech_skills[:5])}")
    elif len(tech_skills) >= 3:
        strengths.append(f"Solid technical skills in {', '.join(tech_skills[:3])}")
    
    # Framework strengths
    frameworks = info["skills"].get("frameworks", [])
    if frameworks:
        strengths.append(f"Proficient in {', '.join(frameworks[:3])} framework")
    
    # Experience strengths
    if info["experience_years"] >= 5:
        strengths.append(f"Extensive experience of {info['experience_years']}+ years in the industry")
    elif info["experience_years"] >= 3:
        strengths.append(f"Good experience of {info['experience_years']} years in the field")
    
    # Project strengths
    if len(info["projects"]) >= 3:
        strengths.append("Successfully delivered multiple projects")
    
    # Education strengths
    if info["education"]:
        strengths.append(f"Strong educational background with {info['education'][0].get('degree', 'degree')}")
    
    # Soft skills
    soft_skills = info["skills"].get("soft_skills", [])
    if soft_skills:
        strengths.append(f"Excellent {', '.join(soft_skills[:3])} skills")
    
    return strengths[:6]

def generate_weaknesses(info):
    """Generate weaknesses based on extracted information"""
    weaknesses = []
    
    # Skills weaknesses
    tech_skills = info["skills"].get("programming_languages", [])
    if len(tech_skills) < 3:
        weaknesses.append("Limited programming language diversity. Consider learning more languages.")
    
    frameworks = info["skills"].get("frameworks", [])
    if len(frameworks) < 2:
        weaknesses.append("Limited framework experience. Consider exploring modern frameworks.")
    
    # Experience weaknesses
    if info["experience_years"] < 2:
        weaknesses.append("Limited professional experience. Consider internships or entry-level positions.")
    elif info["experience_years"] < 4:
        weaknesses.append("Moderate experience. Consider seeking more challenging roles.")
    
    # Project weaknesses
    if len(info["projects"]) < 2:
        weaknesses.append("Limited project portfolio. Consider building personal projects.")
    
    # Certification weaknesses
    if len(info["certifications"]) == 0:
        weaknesses.append("No certifications found. Consider getting certified in your field.")
    
    # Education weaknesses
    if len(info["education"]) == 0:
        weaknesses.append("Education details not provided. Consider adding your educational background.")
    
    # Soft skills
    soft_skills = info["skills"].get("soft_skills", [])
    if len(soft_skills) < 3:
        weaknesses.append("Consider highlighting more soft skills like communication and leadership.")
    
    return weaknesses[:5]

def generate_missing_skills(skills):
    """Generate missing skills suggestions"""
    missing = []
    all_skills = []
    for category in skills.values():
        all_skills.extend(category)
    
    all_skills_lower = [s.lower() for s in all_skills]
    
    # Cloud skills
    if not any(cloud in all_skills_lower for cloud in ['aws', 'azure', 'gcp', 'google cloud']):
        missing.append("Cloud Computing (AWS/Azure/GCP)")
    
    # DevOps
    if not any(devops in all_skills_lower for devops in ['docker', 'kubernetes', 'jenkins', 'ci/cd']):
        missing.append("DevOps and CI/CD Practices")
    
    # Machine Learning
    if not any(ml in all_skills_lower for ml in ['machine learning', 'ai', 'tensorflow', 'pytorch']):
        missing.append("Machine Learning/AI Technologies")
    
    # Agile
    if not any(agile in all_skills_lower for agile in ['agile', 'scrum', 'kanban']):
        missing.append("Agile Methodologies (Scrum/Kanban)")
    
    # Data Analysis
    if not any(data in all_skills_lower for data in ['data analysis', 'data science', 'analytics']):
        missing.append("Data Analysis and Visualization")
    
    # Project Management
    if not any(pm in all_skills_lower for pm in ['project management', 'leadership', 'management']):
        missing.append("Project Management and Leadership")
    
    # Security
    if not any(sec in all_skills_lower for sec in ['security', 'cybersecurity', 'network security']):
        missing.append("Cybersecurity Fundamentals")
    
    # Additional skills
    if not any(api in all_skills_lower for api in ['rest api', 'graphql', 'api']):
        missing.append("RESTful API Development")
    
    return missing[:8]

def generate_career_recommendations(info):
    """Generate career recommendations"""
    recommendations = {
        "paths": [],
        "next_steps": [],
        "improvements": []
    }
    
    # Suggested career paths based on skills and experience
    tech_skills = info["skills"].get("programming_languages", [])
    frameworks = info["skills"].get("frameworks", [])
    exp_years = info["experience_years"]
    
    if exp_years >= 5:
        recommendations["paths"].append("Senior Software Engineer")
        recommendations["paths"].append("Technical Lead")
        recommendations["paths"].append("Solutions Architect")
    elif exp_years >= 3:
        recommendations["paths"].append("Senior Software Engineer")
        recommendations["paths"].append("Team Lead")
        recommendations["paths"].append("Full Stack Developer")
    elif exp_years >= 1:
        recommendations["paths"].append("Software Engineer")
        recommendations["paths"].append("Full Stack Developer")
        recommendations["paths"].append("Frontend/Backend Specialist")
    else:
        recommendations["paths"].append("Junior Developer")
        recommendations["paths"].append("Entry-Level Position")
        recommendations["paths"].append("Internship/Trainee")
    
    # Next steps
    if len(info["certifications"]) == 0:
        recommendations["next_steps"].append("Get certified in cloud technologies (AWS/Azure)")
    
    if len(info["projects"]) < 3:
        recommendations["next_steps"].append("Build a portfolio project to showcase your skills")
    
    if exp_years < 2:
        recommendations["next_steps"].append("Gain more practical experience through internships")
    
    recommendations["next_steps"].append("Network with industry professionals on LinkedIn")
    recommendations["next_steps"].append("Regularly update your skills with online courses")
    
    # Improvements
    if len(tech_skills) < 5:
        recommendations["improvements"].append("Learn additional programming languages")
    
    if len(frameworks) < 3:
        recommendations["improvements"].append("Explore modern frameworks and technologies")
    
    soft_skills = info.get("skills", {}).get("soft_skills", [])
    if len(soft_skills) < 3:
        recommendations["improvements"].append("Develop soft skills like leadership and communication")
    
    return recommendations

def prepare_charts_data(info):
    """Prepare data for charts"""
    # Skills scores
    tech_score = min(95, len(info["skills"].get("programming_languages", [])) * 12 + 20)
    soft_score = min(90, len(info["skills"].get("soft_skills", [])) * 15 + 20)
    exp_score = min(95, info["experience_years"] * 10 + 20)
    edu_score = min(90, len(info["education"]) * 25 + 20)
    project_score = min(90, len(info["projects"]) * 20 + 20)
    leadership_score = 70 if info["skills"].get("soft_skills") and any('lead' in s.lower() for s in info["skills"]["soft_skills"]) else 50
    
    # Skills distribution
    all_tech_skills = info["skills"].get("programming_languages", []) + info["skills"].get("frameworks", [])
    skills_dist_labels = []
    skills_dist_values = []
    
    for skill in all_tech_skills[:10]:
        skills_dist_labels.append(skill[:12])
        base_score = 75
        if any(key in skill.lower() for key in ['python', 'java', 'react', 'aws', 'docker', 'javascript']):
            base_score = 85
        skills_dist_values.append(min(95, base_score + (hash(skill) % 15)))
    
    if not skills_dist_labels:
        skills_dist_labels = ['Python', 'JavaScript', 'React', 'Node.js', 'Docker', 'AWS']
        skills_dist_values = [85, 75, 90, 70, 80, 65]
    
    # ATS breakdown
    ats_keywords = min(95, sum(len(skills) for skills in info["skills"].values()) * 2 + 30)
    ats_formatting = min(90, len(info["experience"]) * 8 + 50)
    ats_experience = min(95, info["experience_years"] * 10 + 30)
    ats_education = min(90, len(info["education"]) * 20 + 40)
    ats_skills = min(95, sum(len(skills) for skills in info["skills"].values()) * 2 + 25)
    
    return {
        "skills_radar": {
            "labels": ["Technical", "Soft Skills", "Experience", "Education", "Projects", "Leadership"],
            "values": [tech_score, soft_score, exp_score, edu_score, project_score, leadership_score]
        },
        "skills_distribution": {
            "labels": skills_dist_labels,
            "values": skills_dist_values
        },
        "experience_timeline": {
            "companies": [exp.get('company', 'Company') for exp in info["experience"][:5]],
            "durations": [exp.get('duration', '1-2 years') for exp in info["experience"][:5]]
        },
        "ats_breakdown": {
            "labels": ["Keywords", "Formatting", "Experience", "Education", "Skills"],
            "values": [ats_keywords, ats_formatting, ats_experience, ats_education, ats_skills]
        }
    }

@app.route('/suggestions', methods=['POST'])
def get_suggestions():
    return jsonify({"suggestions": {
        "content_improvements": [
            "Add more quantifiable achievements with numbers",
            "Use action verbs like 'Developed', 'Led', 'Created'",
            "Include specific technologies and tools you used"
        ],
        "formatting_suggestions": [
            "Use consistent formatting throughout",
            "Keep bullet points concise",
            "Use standard section headings"
        ],
        "keyword_optimization": [
            "Include industry-specific keywords",
            "Match keywords from job description",
            "Add technical skills section"
        ]
    }})

if __name__ == '__main__':
    print("\n🚀 Starting AI Resume Analyzer Server...")
    print("=" * 50)
    print("🌐 Server running at: http://localhost:5000")
    print("📋 API endpoints:")
    print("   GET  /health        - Health check")
    print("   POST /analyze       - Analyze resume")
    print("   POST /suggestions   - Get suggestions")
    print("=" * 50)
    app.run(debug=True, port=5000, host='0.0.0.0')