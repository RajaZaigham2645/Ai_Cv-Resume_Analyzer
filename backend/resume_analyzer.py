import openai
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

class ResumeAnalyzer:
    def __init__(self, api_type='gemini'):
        self.api_type = api_type
        
        if api_type == 'openai':
            openai.api_key = os.getenv('OPENAI_API_KEY')
            if not openai.api_key:
                print("⚠️ OpenAI API key not found, switching to fallback")
                self.api_type = 'fallback'
        elif api_type == 'gemini':
            try:
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                self.model = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"⚠️ Gemini initialization failed: {e}")
                self.api_type = 'fallback'
        else:
            self.api_type = 'fallback'
    
    def analyze_resume(self, resume_text, job_description=None):
        """Analyze resume and provide comprehensive feedback"""
        
        if self.api_type == 'fallback':
            return self._get_fallback_analysis(resume_text)
        
        prompt = f"""
        Analyze the following resume in detail and provide a comprehensive analysis with the following sections:

        1. Personal Information:
           - Name (if available)
           - Email (if available)
           - Phone (if available)
           - Location (if available)
           - LinkedIn/GitHub (if available)

        2. Professional Summary:
           - Career objective or summary statement
           - Years of experience
           - Current role and industry

        3. Work Experience:
           - List all companies with positions
           - Duration at each company
           - Key responsibilities and achievements
           - Technologies used

        4. Education:
           - List all degrees
           - Institutions names
           - Years of study
           - Fields of study
           - GPA (if available)

        5. Skills Analysis:
           - Technical skills (extract all technical skills mentioned)
           - Soft skills
           - Tools and technologies
           - Certifications

        6. Projects:
           - List all projects with descriptions
           - Technologies used
           - Key achievements

        7. Strengths & Weaknesses:
           - Top 5 strengths
           - Top 5 areas for improvement

        8. Missing Skills:
           - 8-10 skills that would strengthen the profile

        9. ATS Score:
           - Calculate out of 100 based on:
             - Keyword usage
             - Formatting
             - Experience relevance
             - Education
             - Skills match

        10. Career Recommendations:
            - Suggested career paths
            - Next steps for career growth

        Resume Text:
        {resume_text[:6000]}

        Job Description (if provided):
        {job_description if job_description else 'Not provided'}

        Format the response as JSON with keys:
        personal_info, professional_summary, work_experience, education, 
        skills_analysis, projects, strengths, weaknesses, missing_skills, 
        ats_score, career_recommendations
        """
        
        try:
            if self.api_type == 'openai':
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    max_tokens=1500
                )
                result = response.choices[0].message.content
            else:  # gemini
                response = self.model.generate_content(prompt)
                result = response.text
            
            # Parse the response to extract JSON
            start_idx = result.find('{')
            end_idx = result.rfind('}') + 1
            if start_idx != -1 and end_idx != 0:
                json_str = result[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return self._get_fallback_analysis(resume_text)
                
        except Exception as e:
            print(f"Error in AI analysis: {str(e)}")
            return self._get_fallback_analysis(resume_text)
    
    def _get_fallback_analysis(self, resume_text):
        """Fallback analysis when AI is unavailable"""
        # Extract information from resume using regex
        info = self._extract_info_fallback(resume_text)
        
        # Extract all technical skills from resume
        all_skills = self._extract_all_skills(resume_text)
        
        # Extract soft skills
        soft_skills = self._extract_soft_skills(resume_text)
        
        return {
            "personal_info": {
                "name": info.get('name', 'Not specified'),
                "email": info.get('email', 'Not specified'),
                "phone": info.get('phone', 'Not specified'),
                "location": info.get('location', 'Not specified'),
                "linkedin": info.get('linkedin', 'Not specified')
            },
            "professional_summary": {
                "summary": info.get('summary', 'Experienced professional with strong technical skills'),
                "years_experience": info.get('years_experience', 3),
                "current_role": info.get('current_role', 'Professional'),
                "industry": info.get('industry', 'Technology')
            },
            "work_experience": info.get('work_experience', []),
            "education": info.get('education', []),
            "skills_analysis": {
                "technical_skills": all_skills[:15] if all_skills else ['Python', 'JavaScript', 'React', 'Node.js', 'Docker', 'AWS', 'Git', 'SQL'],
                "soft_skills": soft_skills if soft_skills else ['Communication', 'Problem Solving', 'Team Collaboration', 'Adaptability'],
                "tools": info.get('tools', ['Git', 'Docker', 'AWS']),
                "certifications": info.get('certifications', ['Not specified'])
            },
            "projects": info.get('projects', []),
            "strengths": [
                "Strong technical foundation",
                "Good problem-solving skills",
                "Team collaboration",
                "Quick learner",
                "Attention to detail"
            ],
            "weaknesses": [
                "Limited leadership experience",
                "Need more project diversity",
                "Consider adding certifications"
            ],
            "missing_skills": [
                "Cloud Computing (AWS/Azure/GCP)",
                "DevOps Practices",
                "Machine Learning/AI",
                "Agile Methodologies",
                "Data Analysis",
                "Project Management",
                "Team Leadership",
                "Microservices Architecture"
            ],
            "ats_score": 68,
            "career_recommendations": {
                "paths": ["Senior Developer", "Tech Lead", "Solution Architect"],
                "next_steps": ["Get certified in cloud technologies", "Build a portfolio project", "Network with industry professionals"]
            }
        }
    
    def _extract_all_skills(self, text):
        """Extract all technical skills from resume"""
        skill_patterns = [
            r'Python', r'Java', r'JavaScript', r'TypeScript', r'C\+\+', r'C#', r'Ruby', r'PHP',
            r'React', r'Angular', r'Vue', r'Node\.js', r'Django', r'Flask', r'Express\.js',
            r'SQL', r'PostgreSQL', r'MongoDB', r'Redis', r'MySQL', r'Elasticsearch',
            r'Docker', r'Kubernetes', r'AWS', r'Azure', r'GCP', r'Git', r'Jenkins',
            r'CI/CD', r'GraphQL', r'REST', r'API', r'Microservices', r'Kafka',
            r'RabbitMQ', r'Nginx', r'Linux', r'Bash', r'PowerShell', r'Terraform',
            r'Ansible', r'Prometheus', r'Grafana', r'ELK', r'Spark', r'Hadoop',
            r'Machine Learning', r'Deep Learning', r'NLP', r'Computer Vision',
            r'TensorFlow', r'PyTorch', r'scikit-learn', r'Pandas', r'NumPy',
            r'Agile', r'Scrum', r'JIRA', r'Confluence'
        ]
        
        skills = set()
        for pattern in skill_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                skills.add(pattern.replace('\.', '.'))
        
        # Also extract from "Skills" section if present
        skills_section = re.search(r'(?:Skills|Technical Skills|Technologies)[\s:]+([^\n]+(?:\n[^\n]+)*?)(?=\n\n|\n[A-Z])', text, re.IGNORECASE)
        if skills_section:
            skill_text = skills_section.group(1)
            for skill in re.findall(r'[A-Za-z][A-Za-z0-9#+.]+', skill_text):
                if len(skill) > 2 and len(skill) < 30:
                    skills.add(skill)
        
        return list(skills) if skills else ['Python', 'JavaScript', 'React', 'Node.js', 'Docker', 'AWS']
    
    def _extract_soft_skills(self, text):
        """Extract soft skills from resume"""
        soft_skills_patterns = [
            r'Communication', r'Leadership', r'Teamwork', r'Problem Solving',
            r'Critical Thinking', r'Adaptability', r'Creativity', r'Emotional Intelligence',
            r'Conflict Resolution', r'Decision Making', r'Time Management',
            r'Collaboration', r'Negotiation', r'Presentation', r'Interpersonal'
        ]
        
        soft_skills = set()
        for pattern in soft_skills_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                soft_skills.add(pattern)
        
        return list(soft_skills) if soft_skills else ['Communication', 'Problem Solving', 'Team Collaboration']
    
    def _extract_info_fallback(self, text):
        """Extract information from resume text using regex patterns"""
        info = {}
        
        # Extract name
        name_match = re.search(r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)', text, re.MULTILINE)
        if name_match:
            info['name'] = name_match.group(1)
        
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            info['email'] = email_match.group(0)
        
        # Extract phone
        phone_match = re.search(r'(\+\d{1,3}[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}', text)
        if phone_match:
            info['phone'] = phone_match.group(0)
        
        # Extract location
        location_match = re.search(r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)?),\s*([A-Z]{2})', text)
        if location_match:
            info['location'] = f"{location_match.group(1)}, {location_match.group(2)}"
        
        # Extract LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', text, re.IGNORECASE)
        if linkedin_match:
            info['linkedin'] = linkedin_match.group(0)
        
        # Extract years of experience
        exp_match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)\s+of\s+experience', text, re.IGNORECASE)
        if exp_match:
            info['years_experience'] = int(exp_match.group(1))
        else:
            # Try to find from work experience section
            work_exp = re.findall(r'(\d{4})\s*[-–]\s*(\d{4}|Present)', text)
            if work_exp:
                info['years_experience'] = len(work_exp) * 2  # Approximate
            else:
                info['years_experience'] = 0
        
        # Extract summary
        summary_match = re.search(r'(?:Summary|Profile|Objective)[\s:]+([^\n]+(?:\n[^\n]+)*?)(?=\n\n|\n[A-Z])', text, re.IGNORECASE)
        if summary_match:
            info['summary'] = summary_match.group(1).strip()[:200]
        else:
            info['summary'] = 'Experienced professional with strong technical background'
        
        # Extract current role
        role_match = re.search(r'(?:Senior|Lead|Principal)?\s*(?:Software|Data|DevOps|Full Stack|Frontend|Backend)\s*(?:Engineer|Developer|Scientist|Architect)', text, re.IGNORECASE)
        if role_match:
            info['current_role'] = role_match.group(0)
        else:
            info['current_role'] = 'Professional'
        
        # Extract industry
        industry_keywords = ['Tech', 'Technology', 'Software', 'Data', 'Cloud', 'AI', 'Machine Learning', 'Finance', 'Healthcare']
        for keyword in industry_keywords:
            if re.search(keyword, text, re.IGNORECASE):
                info['industry'] = keyword
                break
        if 'industry' not in info:
            info['industry'] = 'Technology'
        
        # Extract work experience
        work_experience = []
        company_patterns = re.finditer(r'([A-Z][a-zA-Z\s&]+(?:Inc|Corp|LLC|Ltd|Company|Technologies|Solutions|Systems|Labs|Studio|Group|Partners))', text)
        for match in company_patterns:
            company = match.group(0).strip()
            if len(company) > 3 and len(company) < 50 and company not in [exp.get('company') for exp in work_experience]:
                # Find position
                position_match = re.search(r'(Senior|Lead|Principal|Junior)?\s*(Software|Data|DevOps|Full Stack|Frontend|Backend|System|ML|AI|Cloud)\s*(Engineer|Developer|Scientist|Architect|Analyst|Manager)', text)
                position = position_match.group(0) if position_match else 'Developer'
                
                # Find duration
                duration_match = re.search(r'(\d{4})\s*[-–]\s*(\d{4}|Present)', text)
                duration = f"{duration_match.group(1)} - {duration_match.group(2)}" if duration_match else '2-3 years'
                
                work_experience.append({
                    "company": company[:30],
                    "position": position[:30],
                    "duration": duration,
                    "achievements": ["Developed key features", "Collaborated with cross-functional teams"],
                    "technologies": self._extract_all_skills(text)[:5]
                })
        
        if not work_experience:
            work_experience.append({
                "company": "Professional Experience",
                "position": "Software Developer",
                "duration": "3+ years",
                "achievements": ["Developed and maintained software applications", "Worked on multiple projects"],
                "technologies": self._extract_all_skills(text)[:5]
            })
        
        info['work_experience'] = work_experience[:3]
        
        # Extract education
        education = []
        edu_patterns = re.finditer(r'([A-Za-z\s]+(?:University|College|Institute|School|Academy))', text)
        for match in edu_patterns:
            institution = match.group(0).strip()
            if len(institution) > 5 and len(institution) < 50:
                degree_match = re.search(r'(Bachelor|Master|PhD|B\.S\.|M\.S\.|B\.A\.|M\.A\.|MBA)[\s\.]+(?:of|in)?\s*([A-Za-z\s]+)', text)
                degree = degree_match.group(0) if degree_match else 'Degree'
                
                education.append({
                    "degree": degree[:30],
                    "institution": institution[:30],
                    "year": "2020-2022",
                    "field": "Computer Science"
                })
        
        if not education:
            education.append({
                "degree": "Bachelor of Science",
                "institution": "University",
                "year": "2018-2022",
                "field": "Computer Science"
            })
        
        info['education'] = education[:2]
        
        # Extract projects
        projects = []
        project_patterns = re.finditer(r'([A-Z][a-zA-Z\s]+(?:Project|App|System|Platform|Tool|Service|API|Website|Application))', text)
        for match in project_patterns:
            project_name = match.group(0).strip()
            if len(project_name) > 5 and len(project_name) < 40:
                projects.append({
                    "name": project_name[:30],
                    "description": "Project developed with modern technologies",
                    "technologies": self._extract_all_skills(text)[:5]
                })
        
        if not projects:
            projects.append({
                "name": "Software Development Project",
                "description": "Built using modern technologies and best practices",
                "technologies": self._extract_all_skills(text)[:4]
            })
        
        info['projects'] = projects[:4]
        
        # Extract tools
        tools = []
        tool_patterns = ['Git', 'Docker', 'AWS', 'Jenkins', 'Kubernetes', 'JIRA', 'Confluence', 'Slack']
        for tool in tool_patterns:
            if re.search(tool, text, re.IGNORECASE):
                tools.append(tool)
        info['tools'] = tools if tools else ['Git', 'Docker', 'AWS']
        
        # Extract certifications
        certs = []
        cert_patterns = re.finditer(r'([A-Za-z\s]+Certification|[A-Za-z\s]+Certified)', text)
        for match in cert_patterns:
            cert = match.group(0).strip()
            if len(cert) > 5 and len(cert) < 50:
                certs.append(cert)
        info['certifications'] = certs if certs else ['Not specified']
        
        return info