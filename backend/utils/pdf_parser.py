import PyPDF2
import io
import re
from typing import List, Dict, Any, Optional
import json

class PDFParser:
    def __init__(self):
        pass
    
    def extract_text(self, pdf_file) -> str:
        """Extract complete text from uploaded PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page_num, page in enumerate(pdf_reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    def extract_complete_info(self, text: str) -> Dict[str, Any]:
        """Extract complete information from resume"""
        info = {
            "personal_info": self.extract_personal_info(text),
            "summary": self.extract_summary(text),
            "skills": self.extract_skills(text),
            "experience": self.extract_experience_details(text),
            "education": self.extract_education_details(text),
            "projects": self.extract_project_details(text),
            "certifications": self.extract_certifications(text),
            "achievements": self.extract_achievements(text),
            "languages": self.extract_languages(text),
            "volunteer": self.extract_volunteer(text),
            "publications": self.extract_publications(text),
            "experience_years": self.calculate_experience_years(text)
        }
        return info
    
    def extract_personal_info(self, text: str) -> Dict[str, str]:
        """Extract personal information comprehensively"""
        info = {
            "name": "Not Found",
            "email": "Not Found",
            "phone": "Not Found",
            "location": "Not Found",
            "linkedin": "Not Found",
            "github": "Not Found",
            "website": "Not Found"
        }
        
        # Extract Name - Multiple patterns
        lines = text.strip().split('\n')
        for line in lines[:20]:
            line = line.strip()
            if not line:
                continue
                
            # Pattern 1: Standard name format (2-4 words starting with capital letters)
            name_match = re.match(r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+){1,3})$', line)
            if name_match and len(line.split()) >= 2 and len(line) < 50:
                info['name'] = name_match.group(1)
                break
            
            # Pattern 2: Name with middle initial
            name_match = re.match(r'^([A-Z][a-z]+\s[A-Z]\.\s[A-Z][a-z]+)$', line)
            if name_match:
                info['name'] = name_match.group(1)
                break
        
        # If name still not found, try alternative
        if info['name'] == "Not Found":
            # Look for name in the first few lines
            for line in lines[:10]:
                # Check if line contains common name patterns
                if re.search(r'^[A-Z][a-z]+\s[A-Z][a-z]+', line):
                    info['name'] = line.strip()
                    break
        
        # Extract Email - Multiple patterns
        email_patterns = [
            r'[\w\.-]+@[\w\.-]+\.\w+',
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        ]
        for pattern in email_patterns:
            email_match = re.search(pattern, text)
            if email_match:
                info['email'] = email_match.group(0)
                break
        
        # Extract Phone - Multiple patterns
        phone_patterns = [
            r'(\+\d{1,3}[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}',
            r'\+\d{1,3}\s?\d{3}\s?\d{3}\s?\d{4}',
            r'\d{3}[-.]\d{3}[-.]\d{4}',
            r'\(\d{3}\)\s?\d{3}[-.]\d{4}'
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                info['phone'] = phone_match.group(0)
                break
        
        # Extract Location
        location_patterns = [
            r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)[,.\s]+([A-Z]{2})\s*\d{5}',
            r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)[,.\s]+([A-Z]{2})',
            r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*,\s*[A-Z]{2}'
        ]
        for pattern in location_patterns:
            location_match = re.search(pattern, text)
            if location_match:
                info['location'] = location_match.group(0).strip()
                break
        
        # Extract LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', text, re.IGNORECASE)
        if linkedin_match:
            info['linkedin'] = linkedin_match.group(0)
        
        # Extract GitHub
        github_match = re.search(r'github\.com/[\w-]+', text, re.IGNORECASE)
        if github_match:
            info['github'] = github_match.group(0)
        
        # Extract Website
        website_match = re.search(r'(?:website|portfolio|personal)[\s:]+(https?://[^\s]+)', text, re.IGNORECASE)
        if website_match:
            info['website'] = website_match.group(1)
        
        return info
    
    def extract_summary(self, text: str) -> str:
        """Extract professional summary"""
        summary_patterns = [
            r'(?:Summary|Profile|Objective|About Me|Professional Summary)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+|$)',
            r'^(.*?)(?=\n\n|\n[A-Z][a-z]+)'
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                summary = match.group(1).strip()
                if len(summary) > 30 and len(summary) < 500:
                    return summary
        return "Professional with strong technical skills"
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills categorized"""
        skills = {
            "programming_languages": [],
            "frameworks": [],
            "databases": [],
            "cloud_tools": [],
            "devops": [],
            "soft_skills": [],
            "other": []
        }
        
        # Programming Languages
        lang_patterns = [
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C\\+\\+', 'C#', 'Ruby', 'PHP',
            'Swift', 'Kotlin', 'Go', 'Rust', 'Scala', 'Perl', 'Shell', 'Bash',
            'HTML', 'CSS', 'SASS', 'SCSS', 'SQL'
        ]
        for lang in lang_patterns:
            if re.search(lang, text, re.IGNORECASE):
                skills['programming_languages'].append(lang.replace('\\', ''))
        
        # Frameworks
        framework_patterns = [
            'React', 'Angular', 'Vue', 'Node\\.js', 'Django', 'Flask', 'Express\\.js',
            'Spring', 'Spring Boot', 'ASP\\.NET', 'Rails', 'Laravel', 'Symfony',
            'TensorFlow', 'PyTorch', 'scikit-learn', 'Pandas', 'NumPy',
            'React Native', 'Flutter', 'Xamarin', 'Cordova', 'Ionic',
            'jQuery', 'Bootstrap', 'Tailwind', 'Material-UI', 'Ant Design',
            'Next\\.js', 'Nuxt\\.js', 'Gatsby', 'Remix'
        ]
        for framework in framework_patterns:
            if re.search(framework, text, re.IGNORECASE):
                skills['frameworks'].append(framework.replace('\\', ''))
        
        # Databases
        db_patterns = [
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch', 'Cassandra',
            'Oracle', 'SQLite', 'MariaDB', 'DynamoDB', 'Firebase', 'Neo4j'
        ]
        for db in db_patterns:
            if re.search(db, text, re.IGNORECASE):
                skills['databases'].append(db)
        
        # Cloud & Tools
        cloud_patterns = [
            'AWS', 'Azure', 'GCP', 'Google Cloud', 'Lambda', 'EC2', 'S3', 'RDS',
            'Docker', 'Kubernetes', 'Jenkins', 'Git', 'GitHub', 'GitLab',
            'CI/CD', 'Terraform', 'Ansible', 'Prometheus', 'Grafana', 'ELK',
            'Kafka', 'RabbitMQ', 'Nginx', 'Apache'
        ]
        for cloud in cloud_patterns:
            if re.search(cloud, text, re.IGNORECASE):
                if cloud in ['AWS', 'Azure', 'GCP', 'Google Cloud']:
                    skills['cloud_tools'].append(cloud)
                elif cloud in ['Docker', 'Kubernetes', 'Jenkins', 'CI/CD', 'Terraform', 'Ansible']:
                    skills['devops'].append(cloud)
                else:
                    skills['other'].append(cloud)
        
        # Soft Skills
        soft_skills = [
            'Communication', 'Leadership', 'Teamwork', 'Problem Solving',
            'Critical Thinking', 'Adaptability', 'Creativity', 'Emotional Intelligence',
            'Conflict Resolution', 'Decision Making', 'Time Management',
            'Collaboration', 'Negotiation', 'Presentation', 'Interpersonal',
            'Project Management', 'Agile', 'Scrum', 'Kanban'
        ]
        for skill in soft_skills:
            if re.search(skill, text, re.IGNORECASE):
                skills['soft_skills'].append(skill)
        
        # Limit skills to avoid clutter
        for key in skills:
            skills[key] = list(set(skills[key]))[:15]
        
        return skills
    
    def extract_experience_details(self, text: str) -> List[Dict[str, Any]]:
        """Extract detailed work experience"""
        experiences = []
        
        # Find work experience section
        exp_section = re.search(r'(?:Work Experience|Experience|Employment|Professional Experience)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+|\n[A-Z]{2})', text, re.IGNORECASE | re.DOTALL)
        
        if exp_section:
            exp_text = exp_section.group(1)
            
            # Split by companies (look for company names)
            company_matches = re.finditer(r'([A-Z][a-zA-Z\s&,]+(?:Inc|Corp|LLC|Ltd|Company|Technologies|Solutions|Systems|Labs|Studio|Group|Partners|Services|Consulting|Foundation|University|Hospital|Bank|Fund|Institute|School|Agency|Network|Media|Digital|Creative|Marketing|Software|Tech|Global))', exp_text)
            
            companies = []
            for match in company_matches:
                company = match.group(1).strip()
                if len(company) > 3 and len(company) < 60:
                    companies.append(company)
            
            # If no companies found, try alternative pattern
            if not companies:
                company_matches = re.finditer(r'(?:at|with|@)\s+([A-Z][a-zA-Z\s]+)', exp_text)
                for match in company_matches:
                    company = match.group(1).strip()
                    if len(company) > 3 and len(company) < 50:
                        companies.append(company)
            
            # If still no companies, use "Professional Experience"
            if not companies:
                companies = ["Professional Experience"]
            
            # Extract positions
            positions = []
            position_patterns = [
                r'(Senior|Lead|Principal|Junior|Entry\s*Level|Associate|Executive|Director|Manager|Head)?\s*(Software|Data|DevOps|Full\s*Stack|Frontend|Backend|System|ML|AI|Cloud|Security|Network|Mobile|QA|Dev|Test|Technical|Product|Project|Engineering|Development|Research|Analytics|Design|UI/UX)\s*(Engineer|Developer|Scientist|Architect|Analyst|Manager|Lead|Consultant|Specialist|Administrator|Intern|Director|Head|Executive)',
                r'([A-Z][a-zA-Z\s]+Engineer)',
                r'([A-Z][a-zA-Z\s]+Developer)',
                r'([A-Z][a-zA-Z\s]+Manager)',
                r'([A-Z][a-zA-Z\s]+Consultant)'
            ]
            
            for pattern in position_patterns:
                pos_matches = re.finditer(pattern, exp_text, re.IGNORECASE)
                for match in pos_matches:
                    pos = match.group(0).strip()
                    if len(pos) > 3 and len(pos) < 50 and pos not in positions:
                        positions.append(pos)
            
            if not positions:
                positions = ["Software Engineer"]
            
            # Extract dates
            date_pattern = r'(\d{4})\s*[-–—]\s*(\d{4}|Present|Current)'
            dates = re.findall(date_pattern, exp_text, re.IGNORECASE)
            
            # Extract achievements
            achievements = []
            achievement_matches = re.findall(r'[•·▪◆◇›»\-*]\s*([^\n]+)', exp_text)
            if achievement_matches:
                achievements = [ach.strip() for ach in achievement_matches[:5]]
            
            if not achievements:
                # Look for sentences with action verbs
                action_verbs = ['Developed', 'Built', 'Created', 'Led', 'Managed', 'Designed', 'Implemented', 
                               'Collaborated', 'Delivered', 'Achieved', 'Improved', 'Reduced', 'Increased',
                               'Optimized', 'Architected', 'Spearheaded', 'Initiated', 'Launched']
                for verb in action_verbs:
                    verb_matches = re.finditer(rf'{verb}[^.]*\.', exp_text, re.IGNORECASE)
                    for match in verb_matches:
                        sentence = match.group(0).strip()
                        if len(sentence) > 10 and len(sentence) < 150:
                            achievements.append(sentence)
                        if len(achievements) >= 3:
                            break
                    if len(achievements) >= 3:
                        break
            
            # Extract technologies for each experience
            techs = self.extract_skills(exp_text)
            all_techs = []
            for category in techs.values():
                all_techs.extend(category)
            
            # Create experience entries
            max_entries = max(len(companies), len(positions), len(dates), 1)
            for i in range(max_entries):
                company = companies[i] if i < len(companies) else "Professional Experience"
                position = positions[i] if i < len(positions) else "Developer"
                duration = f"{dates[i][0]} - {dates[i][1]}" if i < len(dates) else "2-3 years"
                
                # Get achievements for this experience
                exp_achievements = []
                if i < len(achievements):
                    exp_achievements = [achievements[i] if i < len(achievements) else "Delivered key projects"]
                else:
                    exp_achievements = ["Developed and maintained software applications", "Collaborated with cross-functional teams"]
                
                experiences.append({
                    "company": company[:40],
                    "position": position[:40],
                    "duration": duration,
                    "achievements": exp_achievements[:3],
                    "technologies": all_techs[:8] if all_techs else ["Python", "JavaScript", "React"]
                })
        
        # If no experience found, try to find internships
        if not experiences:
            internship_match = re.search(r'internship|intern|trainee', text, re.IGNORECASE)
            if internship_match:
                experiences.append({
                    "company": "Internship Experience",
                    "position": "Intern",
                    "duration": "3-6 months",
                    "achievements": ["Gained practical experience", "Worked on real-world projects"],
                    "technologies": ["Various Technologies"]
                })
        
        return experiences[:5]
    
    def extract_education_details(self, text: str) -> List[Dict[str, str]]:
        """Extract detailed education information"""
        education = []
        
        # Find education section
        edu_section = re.search(r'(?:Education|Academic|Qualifications)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)', text, re.IGNORECASE | re.DOTALL)
        
        if edu_section:
            edu_text = edu_section.group(1)
            
            # Extract degrees
            degree_patterns = [
                r'(Bachelor|Master|B\.S\.|M\.S\.|B\.A\.|M\.A\.|MBA|PhD|Ph\.D\.|B\.Tech|M\.Tech|BS|MS|BE|ME|B\.Com|M\.Com|BBA|LLB|JD|MD)\s*(?:of|in)?\s*([^\n,]+)',
                r'(B\.Sc|M\.Sc|B\.Eng|M\.Eng|BBA|MBA|MCA|BCA|MCA)',
                r'(Bachelor of|Master of|Doctor of|Postgraduate)\s*(?:[Ss]cience|[Aa]rts|[Ee]ngineering|[Tt]echnology|[Cc]ommerce|[Ll]aw|[Mm]edicine)'
            ]
            
            degrees = []
            institutions = []
            years = []
            
            # Extract degrees
            for pattern in degree_patterns:
                degree_matches = re.finditer(pattern, edu_text, re.IGNORECASE)
                for match in degree_matches:
                    degree = match.group(0).strip()
                    if len(degree) > 2 and degree not in degrees:
                        degrees.append(degree)
            
            # Extract institutions
            institution_matches = re.finditer(r'([A-Z][a-zA-Z\s]+(?:University|College|Institute|School|Academy|Polytechnic|IIT|NIT|IIIT))', edu_text)
            for match in institution_matches:
                institution = match.group(0).strip()
                if len(institution) > 3 and institution not in institutions:
                    institutions.append(institution)
            
            # Extract years
            year_matches = re.finditer(r'(20\d{2})\s*[-–—]\s*(20\d{2}|Present)', edu_text)
            for match in year_matches:
                years.append(match.group(0))
            
            # Create education entries
            max_entries = max(len(degrees), len(institutions), len(years), 1)
            for i in range(max_entries):
                degree = degrees[i] if i < len(degrees) else "Bachelor's Degree"
                institution = institutions[i] if i < len(institutions) else "University"
                year = years[i] if i < len(years) else "Year"
                field = "Computer Science"
                
                # Try to extract field of study
                field_match = re.search(rf'{re.escape(degree)}[.\s]+(?:in|of)?\s*([^\n,]+)', edu_text)
                if field_match:
                    field = field_match.group(1).strip()[:30]
                
                education.append({
                    "degree": degree[:40],
                    "institution": institution[:40],
                    "year": year,
                    "field": field
                })
        
        # If no education found, try to extract from text
        if not education:
            degree_mentions = ['Bachelor', 'Master', 'B.S.', 'M.S.', 'MBA', 'PhD', 'B.Tech', 'M.Tech']
            for mention in degree_mentions:
                if re.search(mention, text, re.IGNORECASE):
                    education.append({
                        "degree": mention + " Degree",
                        "institution": "University",
                        "year": "Year",
                        "field": "Computer Science"
                    })
                    break
        
        return education[:3]
    
    def extract_project_details(self, text: str) -> List[Dict[str, Any]]:
        """Extract detailed project information"""
        projects = []
        
        # Find projects section
        project_section = re.search(r'(?:Projects|Portfolio|Key Projects|Personal Projects|Academic Projects)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)', text, re.IGNORECASE | re.DOTALL)
        
        if project_section:
            project_text = project_section.group(1)
            
            # Extract project names
            project_patterns = [
                r'([A-Z][a-zA-Z\s]+(?:Project|App|Application|System|Platform|Tool|Service|API|Website|Dashboard|Engine|Framework|Library|Model|Pipeline|Game|Bot|Chatbot|Analytics|Automation|Crawler|Scraper|Solution))',
                r'([A-Z][a-zA-Z\s]+(?:using|with)\s+[A-Za-z]+)'
            ]
            
            for pattern in project_patterns:
                matches = re.finditer(pattern, project_text)
                for match in matches:
                    project_name = match.group(0).strip()
                    if len(project_name) > 5 and len(project_name) < 50:
                        # Find description
                        desc_match = re.search(rf'{re.escape(project_name)}[.\s]+([^.\n]+[.])', project_text)
                        description = desc_match.group(1).strip() if desc_match else "Project developed with modern technologies"
                        
                        # Find technologies
                        techs = self.extract_skills(project_text)
                        all_techs = []
                        for category in techs.values():
                            all_techs.extend(category[:3])
                        
                        # Find achievements
                        achievements = []
                        achievement_matches = re.findall(r'[•·▪◆◇›»\-*]\s*([^\n]+)', project_text)
                        for ach in achievement_matches:
                            if len(ach) > 5 and len(ach) < 100:
                                achievements.append(ach.strip())
                        
                        projects.append({
                            "name": project_name[:35],
                            "description": description[:120],
                            "technologies": all_techs[:6] if all_techs else ["Python", "JavaScript", "React"],
                            "achievements": achievements[:2] if achievements else ["Successfully delivered project"]
                        })
        
        # If no projects found, create from skills
        if not projects:
            skills = self.extract_skills(text)
            all_skills = []
            for category in skills.values():
                all_skills.extend(category[:2])
            
            if all_skills:
                projects.append({
                    "name": f"{all_skills[0]} Application",
                    "description": f"Built using {all_skills[0]} and related technologies",
                    "technologies": all_skills[:4],
                    "achievements": ["Developed full-featured application"]
                })
            else:
                projects.append({
                    "name": "Software Development Project",
                    "description": "Built using modern technologies and best practices",
                    "technologies": ["Python", "JavaScript", "React"],
                    "achievements": ["Successfully delivered project"]
                })
        
        return projects[:4]
    
    def extract_certifications(self, text: str) -> List[str]:
        """Extract certifications"""
        certifications = []
        
        # Find certifications section
        cert_section = re.search(r'(?:Certifications|Certificates|Licenses)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)', text, re.IGNORECASE | re.DOTALL)
        
        if cert_section:
            cert_text = cert_section.group(1)
            cert_matches = re.finditer(r'([A-Z][a-zA-Z\s]+(?:Certification|Certificate|Certified|License))', cert_text)
            for match in cert_matches:
                cert = match.group(0).strip()
                if len(cert) > 3 and cert not in certifications:
                    certifications.append(cert)
        
        # If no certifications found, look for common ones
        common_certs = ['AWS', 'Azure', 'Google Cloud', 'PMP', 'Scrum Master', 'TOGAF', 'ITIL', 'CISSP']
        for cert in common_certs:
            if re.search(cert, text, re.IGNORECASE) and cert not in certifications:
                certifications.append(cert)
        
        return certifications[:5]
    
    def extract_achievements(self, text: str) -> List[str]:
        """Extract achievements"""
        achievements = []
        
        # Look for achievements in text
        achievement_patterns = [
            r'(?:Achievements|Awards|Accomplishments|Recognition)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)',
            r'[•·▪◆◇›»\-*]\s*([^,;]+(?:achieved|won|received|recognized|awarded)[^,;]+)',
        ]
        
        for pattern in achievement_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                achievement = match.group(1).strip()
                if len(achievement) > 10 and len(achievement) < 150:
                    achievements.append(achievement)
        
        return achievements[:5]
    
    def extract_languages(self, text: str) -> List[str]:
        """Extract languages"""
        languages = []
        language_list = ['English', 'Spanish', 'French', 'German', 'Chinese', 'Japanese', 'Arabic', 'Hindi', 'Urdu', 'Bengali', 'Portuguese', 'Russian']
        
        for lang in language_list:
            if re.search(lang, text, re.IGNORECASE):
                languages.append(lang)
        
        return languages
    
    def extract_volunteer(self, text: str) -> List[str]:
        """Extract volunteer experience"""
        volunteer = []
        
        vol_section = re.search(r'(?:Volunteer|Community|Social)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)', text, re.IGNORECASE | re.DOTALL)
        if vol_section:
            vol_text = vol_section.group(1)
            vol_matches = re.finditer(r'([A-Z][a-zA-Z\s]+(?:Volunteer|Community|Organization|Non-profit|Charity))', vol_text)
            for match in vol_matches:
                vol = match.group(0).strip()
                if len(vol) > 3:
                    volunteer.append(vol)
        
        return volunteer[:3]
    
    def extract_publications(self, text: str) -> List[str]:
        """Extract publications"""
        publications = []
        
        pub_section = re.search(r'(?:Publications|Papers|Articles|Research)[\s:]+([^]+?)(?=\n\n|\n[A-Z][a-z]+)', text, re.IGNORECASE | re.DOTALL)
        if pub_section:
            pub_text = pub_section.group(1)
            pub_matches = re.finditer(r'([A-Z][a-zA-Z\s]+(?:Paper|Article|Publication|Research|Journal|Conference))', pub_text)
            for match in pub_matches:
                pub = match.group(0).strip()
                if len(pub) > 3:
                    publications.append(pub)
        
        return publications[:3]
    
    def calculate_experience_years(self, text: str) -> int:
        """Calculate total years of experience"""
        # First, look for explicit experience mention
        exp_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s+of\s+experience',
            r'experience\s+of\s+(\d+)\+?\s*(?:years?|yrs?)',
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional\s+)?experience'
        ]
        
        for pattern in exp_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                years = int(match.group(1))
                if 0 < years <= 50:
                    return years
        
        # Calculate from work experience dates
        date_pattern = r'(\d{4})\s*[-–—]\s*(\d{4}|Present|Current)'
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        
        if dates:
            total_months = 0
            current_year = 2024
            for start, end in dates:
                try:
                    start_year = int(start)
                    if end.lower() in ['present', 'current']:
                        end_year = current_year
                    else:
                        end_year = int(end)
                    
                    if start_year and end_year and start_year <= end_year:
                        total_months += (end_year - start_year) * 12
                except:
                    continue
            
            if total_months > 0:
                years = total_months // 12
                return min(years, 30)
        
        # If student, return 0
        if re.search(r'student|intern', text, re.IGNORECASE):
            return 0
        
        return 0