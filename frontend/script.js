// ============================================
// GLOBAL VARIABLES
// ============================================
let uploadedFile = null;
let analysisResult = null;
let currentFileName = '';

// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const fileInfo = document.getElementById('fileInfo');
const uploadContent = document.getElementById('uploadContent');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingSpinner = document.getElementById('loadingSpinner');
const jobDescription = document.getElementById('jobDescription');

// API Base URL
const API_BASE_URL = 'http://localhost:5000';

// ============================================
// FILE UPLOAD HANDLING
// ============================================
fileInput.addEventListener('change', function(e) {
    if (this.files && this.files[0]) {
        handleFile(this.files[0]);
    }
});

uploadArea.addEventListener('dragover', function(e) {
    e.preventDefault();
    this.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', function(e) {
    e.preventDefault();
    this.classList.remove('dragover');
});

uploadArea.addEventListener('drop', function(e) {
    e.preventDefault();
    this.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleFile(e.dataTransfer.files[0]);
    }
});

uploadArea.addEventListener('click', function(e) {
    if (e.target.closest('.btn-remove')) return;
    if (!uploadedFile) {
        fileInput.click();
    }
});

function handleFile(file) {
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
        showNotification('Please upload a PDF file', 'error');
        return;
    }
    
    if (file.size > 16 * 1024 * 1024) {
        showNotification('File size must be less than 16MB', 'error');
        return;
    }
    
    uploadedFile = file;
    currentFileName = file.name;
    
    uploadContent.style.display = 'none';
    fileInfo.style.display = 'flex';
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    analyzeBtn.disabled = false;
    
    showNotification('File uploaded successfully!', 'success');
}

function removeFile() {
    uploadedFile = null;
    fileInfo.style.display = 'none';
    uploadContent.style.display = 'block';
    fileInput.value = '';
    analyzeBtn.disabled = true;
    resultsSection.style.display = 'none';
    const chartsSection = document.getElementById('chartsSection');
    if (chartsSection) chartsSection.style.display = 'none';
    analysisResult = null;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// ============================================
// MAIN ANALYSIS FUNCTION
// ============================================
async function analyzeResume() {
    if (!uploadedFile) {
        showNotification('Please upload a resume first', 'warning');
        return;
    }
    
    loadingSpinner.style.display = 'block';
    resultsSection.style.display = 'none';
    analyzeBtn.disabled = true;
    analyzeBtn.querySelector('.btn-content span').textContent = 'Analyzing...';
    analyzeBtn.querySelector('.btn-content i').className = 'fas fa-spinner fa-spin';
    
    try {
        const formData = new FormData();
        formData.append('resume', uploadedFile);
        formData.append('job_description', jobDescription.value);
        
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            analysisResult = data;
            displayResults(data);
            resultsSection.style.display = 'block';
            showNotification('Analysis complete! 🎉', 'success');
            
            // Smooth scroll to results
            setTimeout(() => {
                resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 300);
        } else {
            showNotification(data.error || 'Analysis failed', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to connect to server. Please make sure the backend is running.', 'error');
    } finally {
        loadingSpinner.style.display = 'none';
        analyzeBtn.disabled = false;
        analyzeBtn.querySelector('.btn-content span').textContent = 'Analyze Resume';
        analyzeBtn.querySelector('.btn-content i').className = 'fas fa-robot';
    }
}

// ============================================
// DISPLAY RESULTS
// ============================================
function displayResults(data) {
    const analysis = data.analysis;
    const metadata = data.metadata;
    
    displayATSScore(analysis.ats_score);
    displayStrengths(analysis.strengths);
    displayWeaknesses(analysis.weaknesses);
    displayMissingSkills(analysis.missing_skills);
    displayMetadata(metadata);
    animateResults();
}

function displayATSScore(score) {
    const scoreNumber = document.getElementById('atsScore');
    const circle = document.getElementById('atsCircle');
    const scoreStatus = document.getElementById('scoreStatus');
    
    // Update status
    let status = '';
    let color = '#10B981';
    if (score >= 80) {
        status = 'Excellent! 🏆';
        color = '#10B981';
    } else if (score >= 70) {
        status = 'Good! 👍';
        color = '#34D399';
    } else if (score >= 60) {
        status = 'Needs Improvement 📈';
        color = '#F59E0B';
    } else {
        status = 'Needs Attention ⚠️';
        color = '#EF4444';
    }
    scoreStatus.textContent = status;
    scoreStatus.style.color = color;
    
    // Animate number
    let currentScore = 0;
    const interval = setInterval(() => {
        currentScore += 1;
        if (currentScore <= score) {
            scoreNumber.textContent = currentScore;
        } else {
            clearInterval(interval);
        }
    }, 20);
    
    // Update circle
    const circumference = 2 * Math.PI * 54;
    const offset = circumference - (score / 100) * circumference;
    circle.style.strokeDasharray = circumference;
    circle.style.strokeDashoffset = circumference;
    circle.style.stroke = color;
    
    setTimeout(() => {
        circle.style.strokeDashoffset = offset;
    }, 100);
}

function displayStrengths(strengths) {
    const container = document.getElementById('strengthsList');
    const count = document.getElementById('strengthCount');
    if (!container) return;
    if (count) count.textContent = (strengths || []).length;
    container.innerHTML = (strengths || []).map((strength, index) => 
        `<li style="animation-delay: ${index * 0.05}s">${strength}</li>`
    ).join('');
}

function displayWeaknesses(weaknesses) {
    const container = document.getElementById('weaknessesList');
    const count = document.getElementById('weaknessCount');
    if (!container) return;
    if (count) count.textContent = (weaknesses || []).length;
    container.innerHTML = (weaknesses || []).map((weakness, index) => 
        `<li style="animation-delay: ${index * 0.05}s">${weakness}</li>`
    ).join('');
}

function displayMissingSkills(skills) {
    const container = document.getElementById('skillsContainer');
    if (!container) return;
    container.innerHTML = (skills || []).map((skill, index) => 
        `<span class="skill-tag" style="animation-delay: ${index * 0.05}s">${skill}</span>`
    ).join('');
}

function displayMetadata(metadata) {
    const container = document.getElementById('metadataGrid');
    if (!container) return;
    container.innerHTML = `
        <div class="metadata-item">
            <i class="fas fa-file-alt"></i>
            <div>
                <span class="label">File Name</span>
                <span class="value">${metadata.file_name || 'N/A'}</span>
            </div>
        </div>
        <div class="metadata-item">
            <i class="fas fa-font"></i>
            <div>
                <span class="label">Word Count</span>
                <span class="value">${metadata.word_count || 0}</span>
            </div>
        </div>
        <div class="metadata-item">
            <i class="fas fa-briefcase"></i>
            <div>
                <span class="label">Experience</span>
                <span class="value">${metadata.experience_years || 0} years</span>
            </div>
        </div>
        <div class="metadata-item">
            <i class="fas fa-code"></i>
            <div>
                <span class="label">Skills Found</span>
                <span class="value">${metadata.skills_found || 0}</span>
            </div>
        </div>
    `;
}

function animateResults() {
    const cards = document.querySelectorAll('.result-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
            card.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
        }, index * 100);
    });
}

// ============================================
// SUGGESTIONS
// ============================================
async function getSuggestions() {
    if (!analysisResult) {
        showNotification('Please analyze a resume first', 'warning');
        return;
    }
    
    try {
        showNotification('Getting suggestions...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/suggestions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                resume_text: analysisResult.metadata?.resume_text || ''
            })
        });
        
        const data = await response.json();
        
        if (data.suggestions) {
            displaySuggestions(data.suggestions);
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to get suggestions', 'error');
    }
}

function displaySuggestions(suggestions) {
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <button class="modal-close" onclick="this.closest('.modal').remove()">&times;</button>
            <h2><i class="fas fa-lightbulb"></i> Improvement Suggestions</h2>
            
            <div class="suggestion-section">
                <h3>📝 Content Improvements</h3>
                <ul>${suggestions.content_improvements.map(s => `<li>${s}</li>`).join('')}</ul>
            </div>
            
            <div class="suggestion-section">
                <h3>🎨 Formatting Suggestions</h3>
                <ul>${suggestions.formatting_suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
            </div>
            
            <div class="suggestion-section">
                <h3>🔑 Keyword Optimization</h3>
                <ul>${suggestions.keyword_optimization.map(s => `<li>${s}</li>`).join('')}</ul>
            </div>
            
            <div class="suggestion-section">
                <h3>📊 Achievement Quantification</h3>
                <ul>${suggestions.achievement_quantification.map(s => `<li>${s}</li>`).join('')}</ul>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    
    modal.addEventListener('click', function(e) {
        if (e.target === this) this.remove();
    });
}

// ============================================
// DOWNLOAD REPORT
// ============================================
function downloadReport() {
    if (!analysisResult) {
        showNotification('Please analyze a resume first', 'warning');
        return;
    }
    
    const report = generateReport();
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resume_analysis_report_${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showNotification('Report downloaded! 📥', 'success');
}

function generateReport() {
    const analysis = analysisResult.analysis;
    const metadata = analysisResult.metadata;
    const skillsFoundCount = metadata.skills_found || 0;
    const technicalSkills = analysis.skills_analysis?.technical_skills || [];
    
    const lines = [
        '='.repeat(60),
        '         AI RESUME ANALYSIS REPORT',
        '='.repeat(60),
        '',
        `📄 File: ${metadata.file_name || 'Unknown'}`,
        `📊 ATS Score: ${analysis.ats_score || 'N/A'}/100`,
        `📝 Word Count: ${metadata.word_count || 'N/A'}`,
        `💼 Experience: ${metadata.experience_years || 'N/A'} years`,
        `🛠️ Skills Found: ${skillsFoundCount}`,
        '',
        '='.repeat(60),
        '✅ STRENGTHS',
        '='.repeat(60),
        ...analysis.strengths.map((s, i) => `${i+1}. ${s}`),
        '',
        '='.repeat(60),
        '⚠️ AREAS FOR IMPROVEMENT',
        '='.repeat(60),
        ...analysis.weaknesses.map((s, i) => `${i+1}. ${s}`),
        '',
        '='.repeat(60),
        '💡 SUGGESTED SKILLS',
        '='.repeat(60),
        ...analysis.missing_skills.map((s, i) => `${i+1}. ${s}`),
        '',
        '='.repeat(60),
        '🧭 TOP TECHNICAL SKILLS',
        '='.repeat(60),
        ...(technicalSkills.length ? technicalSkills.map((s, i) => `${i+1}. ${s}`) : ['No technical skills available']),
        '',
        '='.repeat(60),
        `Generated by AI Resume Analyzer`,
        new Date().toLocaleString(),
        '='.repeat(60)
    ];
    
    return lines.join('\n');
}

// ============================================
// RESET
// ============================================
function resetAnalyzer() {
    removeFile();
    resultsSection.style.display = 'none';
    const chartsSection = document.getElementById('chartsSection');
    if (chartsSection) chartsSection.style.display = 'none';
    analysisResult = null;
    jobDescription.value = '';
    document.getElementById('charCount').textContent = '0 / 2000';
    window.scrollTo({ top: 0, behavior: 'smooth' });
    showNotification('Ready for new analysis!', 'info');
}

// ============================================
// NOTIFICATIONS
// ============================================
function showNotification(message, type = 'info') {
    const existing = document.querySelector('.notification');
    if (existing) existing.remove();
    
    const icons = {
        success: '✅',
        error: '❌',
        warning: '⚠️',
        info: '💡'
    };
    
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span class="notification-icon">${icons[type] || '💡'}</span>
        <span class="notification-message">${message}</span>
        <button class="notification-close" onclick="this.parentElement.remove()">×</button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentElement) notification.remove();
    }, 5000);
}

// ============================================
// KEYBOARD SHORTCUTS
// ============================================
document.addEventListener('keydown', function(e) {
    if (e.ctrlKey && e.key === 'Enter') {
        e.preventDefault();
        analyzeResume();
    }
    
    if (e.key === 'Escape') {
        const modal = document.querySelector('.modal');
        if (modal) modal.remove();
    }
});

// ============================================
// SERVER CONNECTION CHECK
// ============================================
async function checkServerConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        if (data.status === 'healthy') {
            console.log('✅ Server is running');
        }
    } catch (error) {
        console.warn('⚠️ Server not running');
        showNotification('Server not running. Please start the backend.', 'warning');
    }
}

// ============================================
// INITIALIZATION
// ============================================
document.addEventListener('DOMContentLoaded', function() {
    checkServerConnection();
    console.log('%c🚀 AI Resume Analyzer Loaded!', 'color: #10B981; font-size: 16px; font-weight: bold;');
    console.log('%c💡 Press Ctrl+Enter to analyze', 'color: #34D399; font-size: 14px;');
});

// Expose functions globally
window.analyzeResume = analyzeResume;
window.removeFile = removeFile;
window.getSuggestions = getSuggestions;
window.downloadReport = downloadReport;
window.resetAnalyzer = resetAnalyzer;
window.showNotification = showNotification;

// ============================================
// DISPLAY DETAILED SUMMARY WITH CHARTS
// ============================================

function displayResults(data) {
    const analysis = data.analysis;
    const metadata = data.metadata;
    const charts = data.charts;

    resultsSection.style.display = 'block';
    const chartsSection = document.getElementById('chartsSection');
    if (chartsSection) {
        chartsSection.style.display = 'block';
    }

    const timestamp = document.getElementById('resultTimestamp');
    if (timestamp) {
        timestamp.textContent = new Date().toLocaleString();
    }

    displayATSScore(analysis.ats_score);
    displayStrengths(analysis.strengths);
    displayWeaknesses(analysis.weaknesses);
    displayMissingSkills(analysis.missing_skills);
    displayMetadata(metadata);

    displayPersonalInfo(analysis.personal_info);
    displayProfessionalSummary(analysis.summary || analysis.professional_summary);
    displayWorkExperience(analysis.work_experience);
    displayEducation(analysis.education);
    displaySkillsAnalysis(analysis.skills_analysis);
    displayProjects(analysis.projects);
    displayCareerRecommendations(analysis.career_recommendations);

    const expCount = document.getElementById('expCount');
    const eduCount = document.getElementById('eduCount');
    const projectCount = document.getElementById('projectCount');
    if (expCount) expCount.textContent = (analysis.work_experience || []).length;
    if (eduCount) eduCount.textContent = (analysis.education || []).length;
    if (projectCount) projectCount.textContent = (analysis.projects || []).length;

    if (charts) {
        displayCharts(charts);
    }

    animateResults();
}

// ============================================
// DISPLAY PERSONAL INFORMATION
// ============================================

function displayPersonalInfo(personalInfo) {
    if (!personalInfo) return;
    
    const container = document.getElementById('personalInfoContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="personal-info-grid">
            <div class="info-item">
                <i class="fas fa-user"></i>
                <div>
                    <span class="label">Name</span>
                    <span class="value">${personalInfo.name || 'Not specified'}</span>
                </div>
            </div>
            <div class="info-item">
                <i class="fas fa-envelope"></i>
                <div>
                    <span class="label">Email</span>
                    <span class="value">${personalInfo.email || 'Not specified'}</span>
                </div>
            </div>
            <div class="info-item">
                <i class="fas fa-phone"></i>
                <div>
                    <span class="label">Phone</span>
                    <span class="value">${personalInfo.phone || 'Not specified'}</span>
                </div>
            </div>
            <div class="info-item">
                <i class="fas fa-map-marker-alt"></i>
                <div>
                    <span class="label">Location</span>
                    <span class="value">${personalInfo.location || 'Not specified'}</span>
                </div>
            </div>
            <div class="info-item">
                <i class="fab fa-linkedin"></i>
                <div>
                    <span class="label">LinkedIn</span>
                    <span class="value">${personalInfo.linkedin || 'Not specified'}</span>
                </div>
            </div>
        </div>
    `;
}

// ============================================
// DISPLAY PROFESSIONAL SUMMARY
// ============================================

function displayProfessionalSummary(summary) {
    if (!summary) return;
    
    const container = document.getElementById('summaryContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="summary-content">
            <p class="summary-text">${summary.summary || 'Professional with strong technical background'}</p>
            <div class="summary-stats">
                <div class="stat-item">
                    <span class="stat-value">${summary.years_experience || 0}+</span>
                    <span class="stat-label">Years Experience</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value">${summary.current_role || 'Professional'}</span>
                    <span class="stat-label">Current Role</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value">${summary.industry || 'Technology'}</span>
                    <span class="stat-label">Industry</span>
                </div>
            </div>
        </div>
    `;
}

// ============================================
// DISPLAY WORK EXPERIENCE
// ============================================

function displayWorkExperience(experiences) {
    if (!experiences || experiences.length === 0) {
        const container = document.getElementById('experienceContainer');
        if (container) {
            container.innerHTML = '<p style="color: var(--white-400); text-align: center; padding: 20px;">No work experience found</p>';
        }
        return;
    }
    
    const container = document.getElementById('experienceContainer');
    if (!container) return;
    
    container.innerHTML = experiences.map((exp, index) => {
        const techs = exp.technologies || [];
        return `
            <div class="experience-item" style="animation-delay: ${index * 0.1}s">
                <div class="exp-header">
                    <div class="exp-company">
                        <i class="fas fa-building"></i>
                        <h4>${exp.company || 'Company Name'}</h4>
                    </div>
                    <span class="exp-duration"><i class="far fa-calendar-alt"></i> ${exp.duration || 'Duration'}</span>
                </div>
                <div class="exp-position">${exp.position || 'Position'}</div>
                ${techs.length > 0 ? `
                    <div class="exp-techs">
                        <span class="exp-tech-label"><i class="fas fa-tools"></i> Technologies:</span>
                        ${techs.map(tech => `<span class="tech-tag">${tech}</span>`).join('')}
                    </div>
                ` : ''}
                <ul class="exp-achievements">
                    ${(exp.achievements || ['Key achievement']).map(ach => `<li>${ach}</li>`).join('')}
                </ul>
            </div>
        `;
    }).join('');
}

// ============================================
// DISPLAY EDUCATION
// ============================================

function displayEducation(education) {
    if (!education || education.length === 0) return;
    
    const container = document.getElementById('educationContainer');
    if (!container) return;
    
    container.innerHTML = education.map((edu, index) => `
        <div class="education-item" style="animation-delay: ${index * 0.1}s">
            <div class="edu-header">
                <div class="edu-degree">
                    <i class="fas fa-graduation-cap"></i>
                    <h4>${edu.degree || 'Degree'}</h4>
                </div>
                <span class="edu-year">${edu.year || 'Year'}</span>
            </div>
            <div class="edu-institution">${edu.institution || 'Institution'}</div>
            <div class="edu-field">${edu.field || 'Field of Study'}</div>
            ${edu.gpa ? `<div class="edu-gpa">GPA: ${edu.gpa}</div>` : ''}
        </div>
    `).join('');
}

// ============================================
// DISPLAY SKILLS ANALYSIS
// ============================================

function displaySkillsAnalysis(skills) {
    if (!skills) return;
    
    const technicalSkills = [
        ...(skills.programming_languages || []),
        ...(skills.frameworks || [])
    ];
    const tools = [
        ...(skills.databases || []),
        ...(skills.cloud_tools || []),
        ...(skills.devops || []),
        ...(skills.other || [])
    ];
    
    const container = document.getElementById('skillsAnalysisContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="skills-grid">
            <div class="skill-category">
                <h5><i class="fas fa-code"></i> Technical Skills</h5>
                <div class="skill-tags">
                    ${((technicalSkills.length && technicalSkills) || ['Python', 'JavaScript']).map(s => 
                        `<span class="skill-tag">${s}</span>`
                    ).join('')}
                </div>
            </div>
            <div class="skill-category">
                <h5><i class="fas fa-users"></i> Soft Skills</h5>
                <div class="skill-tags">
                    ${((skills.soft_skills && skills.soft_skills.length && skills.soft_skills) || ['Communication', 'Leadership']).map(s => 
                        `<span class="skill-tag soft">${s}</span>`
                    ).join('')}
                </div>
            </div>
            <div class="skill-category">
                <h5><i class="fas fa-tools"></i> Tools & Technologies</h5>
                <div class="skill-tags">
                    ${((tools.length && tools) || ['Git', 'Docker', 'AWS']).map(s => 
                        `<span class="skill-tag tool">${s}</span>`
                    ).join('')}
                </div>
            </div>
            <div class="skill-category">
                <h5><i class="fas fa-certificate"></i> Certifications</h5>
                <div class="skill-tags">
                    ${((skills.certifications && skills.certifications.length && skills.certifications) || ['Not specified']).map(s => 
                        `<span class="skill-tag cert">${s}</span>`
                    ).join('')}
                </div>
            </div>
        </div>
    `;
}

// ============================================
// DISPLAY PROJECTS
// ============================================

function displayProjects(projects) {
    if (!projects || projects.length === 0) {
        const container = document.getElementById('projectsContainer');
        if (container) {
            container.innerHTML = '<p style="color: var(--white-400); text-align: center; padding: 20px;">No projects found in resume</p>';
        }
        return;
    }
    
    const container = document.getElementById('projectsContainer');
    if (!container) return;
    
    container.innerHTML = projects.map((project, index) => {
        const technologies = project.technologies || ['Various'];
        return `
            <div class="project-item" style="animation-delay: ${index * 0.1}s">
                <div class="project-header">
                    <i class="fas fa-folder-open"></i>
                    <h4>${project.name || 'Project ' + (index + 1)}</h4>
                    <span class="project-tech-count">${technologies.length} techs</span>
                </div>
                <p class="project-description">${project.description || 'Project description not available'}</p>
                <div class="project-techs">
                    ${technologies.map(tech => 
                        `<span class="tech-tag"><i class="fas fa-code"></i> ${tech}</span>`
                    ).join('')}
                </div>
            </div>
        `;
    }).join('');
}

// ============================================
// DISPLAY CAREER RECOMMENDATIONS
// ============================================

function displayCareerRecommendations(recommendations) {
    if (!recommendations) return;
    
    const container = document.getElementById('careerContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="career-content">
            <div class="career-paths">
                <h5><i class="fas fa-road"></i> Suggested Career Paths</h5>
                <ul>
                    ${(recommendations.paths || ['Senior Developer', 'Tech Lead']).map(path => 
                        `<li>${path}</li>`
                    ).join('')}
                </ul>
            </div>
            <div class="career-steps">
                <h5><i class="fas fa-list-check"></i> Next Steps</h5>
                <ul>
                    ${(recommendations.next_steps || ['Get certified', 'Build portfolio']).map(step => 
                        `<li>${step}</li>`
                    ).join('')}
                </ul>
            </div>
        </div>
    `;
}

// ============================================
// DISPLAY CHARTS - FIXED VERSION
// ============================================

function displayCharts(charts) {
    if (!charts) return;
    
    console.log('📊 Displaying charts with data:', charts);
    
    // Use setTimeout to ensure DOM is ready
    setTimeout(() => {
        // Display Radar Chart
        if (charts.skills_radar) {
            drawRadarChart(charts.skills_radar);
        }
        
        // Display Bar Chart
        if (charts.skills_distribution) {
            drawBarChart(charts.skills_distribution);
        }
        
        // Display ATS Breakdown
        if (charts.ats_breakdown) {
            drawHorizontalBarChart(charts.ats_breakdown);
        }
        
        // Display Timeline Chart
        if (charts.experience_timeline) {
            drawTimelineChart(charts.experience_timeline);
        }
    }, 100);
}

// ============================================
// RADAR CHART - FIXED
// ============================================

function drawRadarChart(data) {
    const canvas = document.getElementById('radarChart');
    if (!canvas) {
        console.warn('Radar chart canvas not found');
        return;
    }
    
    const ctx = canvas.getContext('2d');
    const rect = canvas.parentElement.getBoundingClientRect();
    const size = Math.min(rect.width - 40, 400);
    canvas.width = size;
    canvas.height = size;
    
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.35;
    const levels = 5;
    
    ctx.clearRect(0, 0, width, height);
    
    const labels = data.labels || ['Technical', 'Soft Skills', 'Experience', 'Education', 'Projects', 'Leadership'];
    const values = data.values || [85, 75, 90, 70, 80, 65];
    const maxValue = 100;
    
    // Draw grid
    for (let level = 1; level <= levels; level++) {
        const r = (radius / levels) * level;
        ctx.beginPath();
        for (let i = 0; i < labels.length; i++) {
            const angle = (Math.PI * 2 * i) / labels.length - Math.PI / 2;
            const x = centerX + r * Math.cos(angle);
            const y = centerY + r * Math.sin(angle);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.strokeStyle = 'rgba(16, 185, 129, 0.15)';
        ctx.lineWidth = 1;
        ctx.stroke();
    }
    
    // Draw axes
    for (let i = 0; i < labels.length; i++) {
        const angle = (Math.PI * 2 * i) / labels.length - Math.PI / 2;
        const x = centerX + radius * Math.cos(angle);
        const y = centerY + radius * Math.sin(angle);
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(x, y);
        ctx.strokeStyle = 'rgba(16, 185, 129, 0.1)';
        ctx.lineWidth = 1;
        ctx.stroke();
        
        // Labels
        const labelX = centerX + (radius + 25) * Math.cos(angle);
        const labelY = centerY + (radius + 25) * Math.sin(angle);
        ctx.fillStyle = '#9CA3AF';
        ctx.font = '11px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(labels[i] || '', labelX, labelY);
    }
    
    // Draw data
    ctx.beginPath();
    for (let i = 0; i < labels.length; i++) {
        const value = Math.min(values[i] || 0, maxValue);
        const r = (value / maxValue) * radius;
        const angle = (Math.PI * 2 * i) / labels.length - Math.PI / 2;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + r * Math.sin(angle);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.closePath();
    
    // Fill with gradient
    const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius);
    gradient.addColorStop(0, 'rgba(16, 185, 129, 0.3)');
    gradient.addColorStop(1, 'rgba(16, 185, 129, 0.05)');
    ctx.fillStyle = gradient;
    ctx.fill();
    
    ctx.strokeStyle = '#10B981';
    ctx.lineWidth = 2.5;
    ctx.stroke();
    
    // Draw points
    for (let i = 0; i < labels.length; i++) {
        const value = Math.min(values[i] || 0, maxValue);
        const r = (value / maxValue) * radius;
        const angle = (Math.PI * 2 * i) / labels.length - Math.PI / 2;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + r * Math.sin(angle);
        
        // Glow effect
        const glow = ctx.createRadialGradient(x, y, 0, x, y, 10);
        glow.addColorStop(0, 'rgba(16, 185, 129, 0.6)');
        glow.addColorStop(1, 'rgba(16, 185, 129, 0)');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(x, y, 10, 0, Math.PI * 2);
        ctx.fill();
        
        // Point
        ctx.beginPath();
        ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fillStyle = '#10B981';
        ctx.fill();
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 1;
        ctx.stroke();
        
        // Value label
        ctx.fillStyle = '#E5E7EB';
        ctx.font = '9px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'bottom';
        ctx.fillText(Math.round(values[i] || 0), x, y - 8);
    }
}

// ============================================
// BAR CHART - FIXED
// ============================================

function drawBarChart(data) {
    const canvas = document.getElementById('barChart');
    if (!canvas) {
        console.warn('Bar chart canvas not found');
        return;
    }
    
    const ctx = canvas.getContext('2d');
    const rect = canvas.parentElement.getBoundingClientRect();
    const width = Math.min(rect.width - 40, 400);
    const height = 350;
    canvas.width = width;
    canvas.height = height;
    
    const padding = { top: 30, right: 20, bottom: 60, left: 40 };
    const chartWidth = canvas.width - padding.left - padding.right;
    const chartHeight = canvas.height - padding.top - padding.bottom;
    
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const labels = data.labels || ['Python', 'JavaScript', 'React', 'Node.js', 'Docker', 'AWS'];
    const values = data.values || [85, 75, 90, 70, 80, 65];
    const maxValue = Math.max(...values, 100);
    const barWidth = Math.min(chartWidth / labels.length - 8, 40);
    const gap = (chartWidth - barWidth * labels.length) / (labels.length + 1);
    
    // Draw bars
    labels.forEach((label, index) => {
        const x = padding.left + gap + index * (barWidth + gap);
        const barHeight = (values[index] || 0) / maxValue * chartHeight;
        const y = padding.top + chartHeight - barHeight;
        
        // Gradient bar
        const gradient = ctx.createLinearGradient(x, y, x, padding.top + chartHeight);
        gradient.addColorStop(0, '#10B981');
        gradient.addColorStop(0.5, '#34D399');
        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.2)');
        
        // Shadow
        ctx.shadowColor = 'rgba(16, 185, 129, 0.2)';
        ctx.shadowBlur = 10;
        ctx.shadowOffsetY = 2;
        
        // Rounded bar
        const radius = 4;
        ctx.beginPath();
        ctx.moveTo(x, y + radius);
        ctx.quadraticCurveTo(x, y, x + radius, y);
        ctx.lineTo(x + barWidth - radius, y);
        ctx.quadraticCurveTo(x + barWidth, y, x + barWidth, y + radius);
        ctx.lineTo(x + barWidth, padding.top + chartHeight);
        ctx.lineTo(x, padding.top + chartHeight);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();
        
        ctx.shadowBlur = 0;
        
        // Value on top
        ctx.fillStyle = '#E5E7EB';
        ctx.font = '10px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'bottom';
        ctx.fillText(Math.round(values[index] || 0), x + barWidth / 2, y - 6);
        
        // Label below
        ctx.fillStyle = '#9CA3AF';
        ctx.font = '9px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        const displayLabel = label.length > 12 ? label.substring(0, 10) + '..' : label;
        ctx.fillText(displayLabel, x + barWidth / 2, padding.top + chartHeight + 8);
    });
}

// ============================================
// HORIZONTAL BAR CHART - FIXED
// ============================================

function drawHorizontalBarChart(data) {
    const canvas = document.getElementById('horizontalBarChart');
    if (!canvas) {
        console.warn('Horizontal bar chart canvas not found');
        return;
    }
    
    const ctx = canvas.getContext('2d');
    const rect = canvas.parentElement.getBoundingClientRect();
    const width = Math.min(rect.width - 40, 600);
    const height = 300;
    canvas.width = width;
    canvas.height = height;
    
    const padding = { top: 20, right: 50, bottom: 20, left: 100 };
    const chartWidth = canvas.width - padding.left - padding.right;
    const chartHeight = canvas.height - padding.top - padding.bottom;
    
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const labels = data.labels || ['Keywords', 'Formatting', 'Experience', 'Education', 'Skills'];
    const values = data.values || [75, 80, 70, 85, 78];
    const maxValue = Math.max(...values, 100);
    const barHeight = Math.min((chartHeight / labels.length) - 6, 30);
    const gap = (chartHeight - barHeight * labels.length) / (labels.length + 1);
    
    // Draw bars
    labels.forEach((label, index) => {
        const y = padding.top + gap + index * (barHeight + gap);
        const barWidth = (values[index] || 0) / maxValue * chartWidth;
        
        // Background bar
        ctx.fillStyle = 'rgba(255, 255, 255, 0.03)';
        ctx.beginPath();
        ctx.roundRect(padding.left, y, chartWidth, barHeight, 4);
        ctx.fill();
        
        // Main bar with gradient
        const gradient = ctx.createLinearGradient(padding.left, y, padding.left + barWidth, y);
        const percentage = (values[index] || 0) / 100;
        if (percentage > 0.7) {
            gradient.addColorStop(0, '#10B981');
            gradient.addColorStop(1, '#34D399');
        } else if (percentage > 0.5) {
            gradient.addColorStop(0, '#F59E0B');
            gradient.addColorStop(1, '#FBBF24');
        } else {
            gradient.addColorStop(0, '#EF4444');
            gradient.addColorStop(1, '#F87171');
        }
        
        ctx.shadowColor = 'rgba(16, 185, 129, 0.2)';
        ctx.shadowBlur = 8;
        ctx.shadowOffsetX = 0;
        ctx.shadowOffsetY = 2;
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.roundRect(padding.left, y, barWidth, barHeight, 4);
        ctx.fill();
        
        ctx.shadowBlur = 0;
        
        // Label
        ctx.fillStyle = '#E5E7EB';
        ctx.font = '11px Inter, sans-serif';
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.fillText(label, padding.left - 12, y + barHeight / 2);
        
        // Value
        ctx.fillStyle = '#9CA3AF';
        ctx.font = '10px Inter, sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText(Math.round(values[index] || 0) + '%', padding.left + barWidth + 8, y + barHeight / 2);
        
        // Score indicator
        const score = Math.round(values[index] || 0);
        const color = score >= 70 ? '#10B981' : (score >= 50 ? '#F59E0B' : '#EF4444');
        ctx.fillStyle = color;
        ctx.font = '8px Inter, sans-serif';
        ctx.textAlign = 'right';
        ctx.textBaseline = 'bottom';
        const status = score >= 70 ? '✅ Good' : (score >= 50 ? '⚠️ Average' : '❌ Needs Work');
        ctx.fillText(status, padding.left + barWidth - 6, y - 2);
    });
}

// ============================================
// TIMELINE CHART - NEW
// ============================================

function drawTimelineChart(data) {
    const canvas = document.getElementById('timelineChart');
    if (!canvas) {
        console.warn('Timeline chart canvas not found');
        return;
    }
    
    const ctx = canvas.getContext('2d');
    const rect = canvas.parentElement.getBoundingClientRect();
    const width = Math.min(rect.width - 40, 600);
    const height = 200;
    canvas.width = width;
    canvas.height = height;
    
    const padding = { top: 30, right: 20, bottom: 30, left: 20 };
    const chartWidth = canvas.width - padding.left - padding.right;
    const chartHeight = canvas.height - padding.top - padding.bottom;
    
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const companies = data.companies || ['Company A', 'Company B', 'Company C'];
    const durations = data.durations || ['2 years', '3 years', '1 year'];
    
    if (companies.length === 0) {
        ctx.fillStyle = '#9CA3AF';
        ctx.font = '14px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('No experience data available', canvas.width / 2, canvas.height / 2);
        return;
    }
    
    // Draw timeline
    const yPositions = [];
    const startY = padding.top + 20;
    const endY = padding.top + chartHeight - 20;
    const step = (endY - startY) / (companies.length - 1 || 1);
    
    // Draw line
    ctx.beginPath();
    ctx.moveTo(padding.left + 20, startY);
    ctx.lineTo(padding.left + 20, endY);
    ctx.strokeStyle = 'rgba(16, 185, 129, 0.2)';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 5]);
    ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw nodes
    companies.forEach((company, index) => {
        const y = startY + index * step;
        yPositions.push(y);
        
        // Node glow
        const glow = ctx.createRadialGradient(padding.left + 20, y, 0, padding.left + 20, y, 15);
        glow.addColorStop(0, 'rgba(16, 185, 129, 0.3)');
        glow.addColorStop(1, 'rgba(16, 185, 129, 0)');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(padding.left + 20, y, 15, 0, Math.PI * 2);
        ctx.fill();
        
        // Node circle
        ctx.beginPath();
        ctx.arc(padding.left + 20, y, 6, 0, Math.PI * 2);
        ctx.fillStyle = '#10B981';
        ctx.fill();
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 2;
        ctx.stroke();
        
        // Company name
        ctx.fillStyle = '#E5E7EB';
        ctx.font = '11px Inter, sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText(company, padding.left + 35, y);
        
        // Duration
        ctx.fillStyle = '#9CA3AF';
        ctx.font = '9px Inter, sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'top';
        ctx.fillText(durations[index] || 'N/A', padding.left + 35, y + 6);
    });
}

// ============================================
// ROUND RECT HELPER (for older browsers)
// ============================================

if (!CanvasRenderingContext2D.prototype.roundRect) {
    CanvasRenderingContext2D.prototype.roundRect = function(x, y, w, h, r) {
        if (r > w/2) r = w/2;
        if (r > h/2) r = h/2;
        this.moveTo(x + r, y);
        this.arcTo(x + w, y, x + w, y + h, r);
        this.arcTo(x + w, y + h, x, y + h, r);
        this.arcTo(x, y + h, x, y, r);
        this.arcTo(x, y, x + w, y, r);
        return this;
    };
}