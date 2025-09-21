// static/js/script.js
document.addEventListener('DOMContentLoaded', function() {
    // Tab functionality
    const tabLinks = document.querySelectorAll('.tab-link');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabLinks.forEach(link => {
        link.addEventListener('click', () => {
            const tabId = link.getAttribute('data-tab');
            
            // Update active tab
            tabLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show corresponding content
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${tabId}-tab`) {
                    content.classList.add('active');
                }
            });
        });
    });
    
    // Skills input functionality
    const skillInput = document.getElementById('skill-input');
    const addSkillBtn = document.getElementById('add-skill');
    const skillsList = document.getElementById('skills-list');
    const skills = [];
    
    addSkillBtn.addEventListener('click', () => {
        const skill = skillInput.value.trim();
        if (skill && !skills.includes(skill)) {
            skills.push(skill);
            renderSkills();
            skillInput.value = '';
        }
    });
    
    function renderSkills() {
        skillsList.innerHTML = '';
        skills.forEach(skill => {
            const skillTag = document.createElement('div');
            skillTag.className = 'skill-tag';
            skillTag.innerHTML = `
                ${skill}
                <button type="button" data-skill="${skill}">×</button>
            `;
            skillsList.appendChild(skillTag);
        });
        
        // Add event listeners to remove buttons
        document.querySelectorAll('.skill-tag button').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const skillToRemove = e.target.getAttribute('data-skill');
                const index = skills.indexOf(skillToRemove);
                if (index !== -1) {
                    skills.splice(index, 1);
                    renderSkills();
                }
            });
        });
    }
    
    // Analyze button functionality
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultsSection = document.getElementById('results');
    
    analyzeBtn.addEventListener('click', () => {
        const careerGoal = document.getElementById('career-goal').value;
        
        if (!careerGoal) {
            alert('Please select a career goal');
            return;
        }
        
        // Get data based on active tab
        let resumeText = '';
        if (document.getElementById('resume-tab').classList.contains('active')) {
            resumeText = document.getElementById('resume-text').value;
        }
        
        // Prepare request data
        const requestData = {
            resume: resumeText,
            skills: skills,
            career_goal: careerGoal
        };
        
        // Show loading state
        analyzeBtn.textContent = 'Analyzing...';
        analyzeBtn.disabled = true;
        
        // Send request to backend
        fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        })
        .then(response => response.json())
        .then(data => {
            displayResults(data, careerGoal);
            resultsSection.classList.remove('hidden');
            analyzeBtn.textContent = 'Analyze My Skills';
            analyzeBtn.disabled = false;
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
            analyzeBtn.textContent = 'Analyze My Skills';
            analyzeBtn.disabled = false;
        });
    });
    
    function displayResults(data, careerGoal) {
        // Greeting and summary
        document.getElementById('greeting').innerHTML = `
            <p>Hello there! You're already on a great path toward becoming a ${careerGoal}. 
            Based on your current skills, let's build a personalized roadmap to help you reach your goal!</p>
        `;
        
        // Extracted skills
        const extractedSkillsHtml = data.extracted_skills.length > 0 
            ? data.extracted_skills.map(skill => `<span class="skill-item">${skill}</span>`).join('')
            : '<p>No skills extracted from resume.</p>';
        document.getElementById('extracted-skills').innerHTML = extractedSkillsHtml;
        
        // Matching skills
        const matchingSkillsHtml = data.matching_skills.length > 0
            ? data.matching_skills.map(skill => `<span class="skill-item">${skill}</span>`).join('')
            : '<p>No matching skills found for your career goal.</p>';
        document.getElementById('matching-skills').innerHTML = matchingSkillsHtml;
        
        // Missing skills
        const missingSkillsHtml = data.missing_skills.length > 0
            ? data.missing_skills.map(skill => `<span class="skill-item">${skill}</span>`).join('')
            : '<p>You have all the required skills for this career path! Consider exploring advanced topics.</p>';
        document.getElementById('missing-skills').innerHTML = missingSkillsHtml;
        
        // Roadmap
        const roadmapHtml = `
            <div class="roadmap-level">
                <h3>Beginner Level</h3>
                <p>${data.roadmap.Beginner || 'Roadmap not available for this career.'}</p>
            </div>
            <div class="roadmap-level">
                <h3>Intermediate Level</h3>
                <p>${data.roadmap.Intermediate || ''}</p>
            </div>
            <div class="roadmap-level">
                <h3>Advanced Level</h3>
                <p>${data.roadmap.Advanced || ''}</p>
            </div>
        `;
        document.getElementById('roadmap').innerHTML = roadmapHtml;
        
        // Resources
        const resourcesHtml = `
            <div class="resource-type">
                <h3>Free Options</h3>
                <ul>
                    ${data.resources.free ? data.resources.free.map(item => `<li>${item}</li>`).join('') : '<li>No free resources listed</li>'}
                </ul>
            </div>
            <div class="resource-type">
                <h3>Paid Options</h3>
                <ul>
                    ${data.resources.paid ? data.resources.paid.map(item => `<li>${item}</li>`).join('') : '<li>No paid resources listed</li>'}
                </ul>
            </div>
        `;
        document.getElementById('resources').innerHTML = resourcesHtml;
        
        // News
        const newsHtml = data.news.length > 0
            ? data.news.map(item => `<div class="news-item">${item}</div>`).join('')
            : '<p>No recent news available for this career.</p>';
        document.getElementById('news').innerHTML = newsHtml;
        
        // Quiz
        const quizHtml = data.quiz.length > 0
            ? data.quiz.map((q, index) => `
                <div class="quiz-item">
                    <div class="quiz-question">Q${index + 1}: ${q.question}</div>
                    <ul class="quiz-options">
                        ${q.options.map(opt => `<li>${opt}</li>`).join('')}
                    </ul>
                    <div class="quiz-answer" id="answer-${index}">
                        <strong>Answer:</strong> ${q.answer}
                    </div>
                    <button onclick="document.getElementById('answer-${index}').style.display='block'">Show Answer</button>
                </div>
            `).join('')
            : '<p>No quiz available for this career.</p>';
        document.getElementById('quiz').innerHTML = quizHtml;
        
        // Closing note
        document.getElementById('closing').innerHTML = `
            <p>You've got a solid foundation, and with dedication and the right resources, 
            you can absolutely turn your dream of becoming a ${careerGoal} into reality! 
            Remember that every expert was once a beginner. Keep learning, stay curious, 
            and don't hesitate to reach out to communities for support. You've got this! 💪</p>
        `;
    }
});