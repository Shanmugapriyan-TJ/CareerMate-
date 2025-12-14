/* ===== CareerMate - Updated app.js ===== */
const API_URL = "http://localhost:8000";

document.addEventListener("DOMContentLoaded", () => {
    // Elements
    const dropArea = document.getElementById("dropArea");
    const resumeUpload = document.getElementById("resumeUpload");
    const resumeTextInput = document.getElementById("resumeTextInput");
    const toggleResumeText = document.getElementById("toggleResumeText");
    const analyzeBtn = document.getElementById("analyzeBtn");
    const jdInput = document.getElementById("jdInput");
    const resultsSection = document.getElementById("resultsSection");
    const loadingOverlay = document.getElementById("loadingOverlay");
    const errorContainer = document.getElementById("errorContainer");
    const errorMsg = document.getElementById("errorMsg");

    // State
    const MAX_FILE_SIZE = 4 * 1024 * 1024; // 4MB

    function showError(message) {
        errorContainer.classList.remove("hidden");
        errorMsg.textContent = message;
    }

    function clearError() {
        errorContainer.classList.add("hidden");
        errorMsg.textContent = "";
    }

    // Toggle between file upload and text input
    toggleResumeText.addEventListener("click", (e) => {
        console.log("Toggle Button Clicked");
        e.preventDefault();
        clearError();

        // Check current state (check both class and inline style)
        const isTextHidden = resumeTextInput.classList.contains("hidden") ||
            resumeTextInput.style.display === "none" ||
            !resumeTextInput.style.display;

        if (isTextHidden) {
            // Show Text Input, Hide File Upload
            resumeTextInput.classList.remove("hidden");
            resumeTextInput.style.display = "block";
            dropArea.style.display = "none";
            toggleResumeText.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                    <polyline points="17 8 12 3 7 8"/>
                    <line x1="12" y1="3" x2="12" y2="15"/>
                </svg>
                Upload a file instead
            `;
            resumeUpload.value = "";
            const uploadText = dropArea.querySelector(".upload-text");
            if (uploadText) uploadText.textContent = "Drop your resume here";
        } else {
            // Show File Upload, Hide Text Input
            resumeTextInput.classList.add("hidden");
            resumeTextInput.style.display = "none";
            dropArea.style.display = "block";
            toggleResumeText.innerHTML = `
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="9 11 12 14 22 4"/>
                    <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
                </svg>
                Paste text instead
            `;
            resumeTextInput.value = "";
        }
    });

    // File Drop Logic - Click handler for drop area
    dropArea.addEventListener("click", (e) => {
        console.log("Drop Area Clicked");
        // Don't trigger if clicking the input itself or the toggle button
        if (e.target === resumeUpload || e.target.closest('#toggleResumeText')) {
            return;
        }
        clearError();
        resumeUpload.click();
    });

    // Drag & Drop visual feedback (handled on input which bubbles)
    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.add('highlight'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.remove('highlight'), false);
    });

    // Handle file selection (via click or drop on the input itself)
    resumeUpload.addEventListener("change", () => {
        console.log("File Input Changed - Files:", resumeUpload.files.length);
        clearError();
        handleFiles(resumeUpload.files);
    });

    // Prevent default drag behaviors document-wide to ensure drop works
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            if (file.size > MAX_FILE_SIZE) {
                showError("File is too large. Max size is 4MB.");
                resumeUpload.value = "";
                return;
            }
            resumeUpload.files = files;
            updateFileMsg(file.name);
        }
    }

    function updateFileMsg(filename) {
        const uploadText = dropArea.querySelector(".upload-text");
        if (uploadText) {
            uploadText.textContent = `Selected: ${filename}`;
        }
        dropArea.classList.add("highlight");
    }

    // Analysis Logic
    analyzeBtn.addEventListener("click", async () => {
        console.log("Analyze Button Clicked");
        clearError();
        const jd = jdInput.value.trim();

        if (!jd) {
            showError("Please provide a Job Description.");
            jdInput.focus();
            return;
        }

        const isFileMode = dropArea.style.display !== "none";
        const resumeFile = resumeUpload.files[0];
        const resumeText = resumeTextInput.value.trim();

        console.log("Analysis Mode:", isFileMode ? "File" : "Text");
        console.log("JD Length:", jd.length);
        if (isFileMode) console.log("File Selected:", resumeFile ? resumeFile.name : "None");

        if (isFileMode && !resumeFile) {
            showError("Please upload a resume PDF.");
            return;
        }

        if (!isFileMode && !resumeText) {
            showError("Please paste your resume text.");
            return;
        }

        // Show loading immediately
        loadingOverlay.classList.remove("hidden");
        resultsSection.classList.add("hidden");

        // Prepare payload
        const formData = new FormData();
        formData.append("jd_text", jd);

        if (isFileMode) {
            formData.append("resume_file", resumeFile);
        } else {
            formData.append("resume_text", resumeText);
        }

        try {
            console.log("Sending Analysis Request to Backend...");
            const response = await fetch(`${API_URL}/analyze`, {
                method: "POST",
                body: formData
            });

            if (!response.ok) {
                const err = await response.json().catch(() => ({}));
                throw new Error(err.detail || `Analysis failed: ${response.status}`);
            }

            const data = await response.json();
            sessionStorage.setItem("careerMateAnalysis", JSON.stringify(data));
            renderResults(data);
            triggerConfetti(); // Celebrate success!

        } catch (error) {
            console.error("Analysis API Error:", error);
            showError(error.message);
        } finally {
            loadingOverlay.classList.add("hidden");
        }
    });

    // Restore state if available
    // LOGIC REMOVED per user request to reset on refresh
    // const savedData = sessionStorage.getItem("careerMateAnalysis");
    // if (savedData) { ... }

    function renderResults(data) {
        resultsSection.classList.remove("hidden");

        // Scroll smoothly to results
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);

        // Score Animation - Updated selectors
        const scoreNumber = document.querySelector(".score-number");
        const scoreProgress = document.querySelector(".score-progress");
        const score = data.score || 0;
        const validScore = Math.max(0, Math.min(100, score));

        // Animate score number
        if (scoreNumber) {
            scoreNumber.textContent = validScore + "%";
        }

        // Animate circular progress
        if (scoreProgress) {
            const radius = 90;
            const circumference = 2 * Math.PI * radius;

            // Set initial state (empty)
            scoreProgress.style.strokeDasharray = `${circumference}`;
            scoreProgress.style.strokeDashoffset = `${circumference}`;

            // Force reflow
            scoreProgress.getBoundingClientRect();

            // Calculate target offset
            const offset = circumference - (validScore / 100) * circumference;

            // Trigger animation
            setTimeout(() => {
                scoreProgress.style.strokeDashoffset = `${offset}`;
            }, 100);

            // Color coding
            if (validScore >= 80) scoreProgress.style.stroke = "#48bb78"; // Green
            else if (validScore >= 50) scoreProgress.style.stroke = "#ed8936"; // Orange
            else scoreProgress.style.stroke = "#f56565"; // Red
        }

        // Skills - Updated to use skill-tags class
        const matchedList = document.getElementById("matchedList");
        if (matchedList) {
            if (data.matched_skills && data.matched_skills.length > 0) {
                matchedList.innerHTML = data.matched_skills.map(s =>
                    `<span class="skill-tag">${s}</span>`
                ).join("");
            } else {
                matchedList.innerHTML = `<span class="skill-tag" style="background:#f1f5f9;color:#64748b;border:2px solid #cbd5e1">None Found</span>`;
            }
        }

        const missingList = document.getElementById("missingList");
        if (missingList) {
            if (data.missing_skills && data.missing_skills.length > 0) {
                missingList.innerHTML = data.missing_skills.map(s =>
                    `<span class="skill-tag">${s}</span>`
                ).join("");
            } else {
                missingList.innerHTML = `<span class="skill-tag" style="background:#dcfce7;color:#166534;border:2px solid #48bb78">All Skills Matched!</span>`;
            }
        }

        // Gap Analysis
        const gapAnalysisText = document.getElementById("gapAnalysisText");
        if (gapAnalysisText) {
            gapAnalysisText.textContent = data.gap_analysis_text || "No analysis generated.";
        }


        // Suggestions, Courses, Projects
        renderList("suggestionsList", data.suggestions);
        renderList("coursesList", data.recommended_courses);
        renderList("projectsList", data.recommended_projects);

        // Load Inline Analytics
        loadInlineAnalytics();
    }

    function renderList(id, items) {
        const el = document.getElementById(id);
        if (!el) return;

        if (items && items.length > 0) {
            el.innerHTML = items.map(i => {
                // Handle both strings and objects
                if (typeof i === 'string') {
                    return `<li>${i}</li>`;
                } else if (typeof i === 'object' && i !== null) {
                    // Handle object format (e.g., {title: "", description: "", technologies: []})
                    const title = i.title || i.name || 'Project';
                    const desc = i.description || '';
                    const tech = i.technologies ? ` (${Array.isArray(i.technologies) ? i.technologies.join(', ') : i.technologies})` : '';
                    return `<li><strong>${title}</strong>${tech}${desc ? ': ' + desc : ''}</li>`;
                } else {
                    return `<li>${String(i)}</li>`;
                }
            }).join("");
        } else {
            el.innerHTML = "<li>No specific recommendations.</li>";
        }
    }

    async function loadInlineAnalytics() {
        try {
            const response = await fetch(`${API_URL}/api/analytics/stats`);
            if (!response.ok) return;
            const stats = await response.json();

            // Stats
            const totalEl = document.getElementById('totalAnalyses');
            if (totalEl) totalEl.textContent = stats.total_analyses || 0;

            const avgEl = document.getElementById('avgScore');
            if (avgEl) avgEl.textContent = `${stats.average_score || 0}%`;

            // Top missing skills
            const skillsContainer = document.getElementById('topSkills');
            if (skillsContainer) {
                if (stats.top_missing_skills && stats.top_missing_skills.length > 0) {
                    // Take top 5
                    skillsContainer.innerHTML = stats.top_missing_skills.slice(0, 5).map(item => `
                        <span class="skill-tag missing" style="font-size: 0.85rem;">
                            ${item.skill} 
                            <span style="opacity: 0.7; font-size: 0.75rem; margin-left: 4px;">(${item.percentage}%)</span>
                        </span>
                    `).join('');
                } else {
                    skillsContainer.innerHTML = '<span style="color: var(--text-secondary); font-size: 0.9rem;">No data yet</span>';
                }
            }

            // Job Categories
            const jobCatContainer = document.getElementById('jobCategories');
            if (jobCatContainer && stats.job_categories) {
                const categories = Object.entries(stats.job_categories)
                    .sort((a, b) => b[1].count - a[1].count)
                    .slice(0, 3); // Top 3

                if (categories.length > 0) {
                    jobCatContainer.innerHTML = categories.map(([cat, data]) => `
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem; font-size: 0.9rem;">
                            <span>${cat}</span>
                            <span style="font-weight: 600;">${data.count}</span>
                        </div>
                     `).join('');
                }
            }

        } catch (error) {
            console.error('Error loading inline analytics:', error);
        }
    }

    // Creative Confetti Effect
    function triggerConfetti() {
        const duration = 3000;
        const animationEnd = Date.now() + duration;
        const defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 9999 };

        // Simple custom confetti implementation since we can't use external libs easily
        // Creating a canvas for particle effects
        const canvas = document.createElement('canvas');
        canvas.style.position = 'fixed';
        canvas.style.top = '0';
        canvas.style.left = '0';
        canvas.style.width = '100%';
        canvas.style.height = '100%';
        canvas.style.pointerEvents = 'none';
        canvas.style.zIndex = '9999';
        document.body.appendChild(canvas);

        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const particles = [];
        const particleCount = 150;
        const colors = ['#1ABCFE', '#0ACF83', '#A259FF', '#F24E1E', '#FFD700'];

        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height - canvas.height, // Start above screen
                color: colors[Math.floor(Math.random() * colors.length)],
                size: Math.random() * 5 + 5,
                speedY: Math.random() * 3 + 2,
                speedX: Math.random() * 2 - 1,
                rotation: Math.random() * 360
            });
        }

        let animationId;

        function animate() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            let activeParticles = 0;

            particles.forEach(p => {
                p.y += p.speedY;
                p.x += p.speedX;
                p.rotation += 2;

                ctx.save();
                ctx.translate(p.x, p.y);
                ctx.rotate(p.rotation * Math.PI / 180);
                ctx.fillStyle = p.color;
                ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size);
                ctx.restore();

                if (p.y < canvas.height) activeParticles++;
            });

            if (activeParticles > 0 && Date.now() < animationEnd + 1000) {
                animationId = requestAnimationFrame(animate);
            } else {
                canvas.remove();
                cancelAnimationFrame(animationId);
            }
        }

        animate();
    }
});
