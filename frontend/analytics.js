const API_URL = "http://localhost:8000";

async function loadAnalytics() {
    try {
        const response = await fetch(`${API_URL}/api/analytics/stats`);
        const stats = await response.json();

        // Update summary stats
        document.getElementById('totalAnalyses').textContent = stats.total_analyses;
        document.getElementById('avgScore').textContent = `${stats.average_score}%`;

        // Update score distribution
        const total = stats.total_analyses || 1;
        const dist = stats.score_distribution;

        document.getElementById('excellentBar').style.width = `${(dist.excellent / total) * 100}%`;
        document.getElementById('excellentCount').textContent = dist.excellent;

        document.getElementById('goodBar').style.width = `${(dist.good / total) * 100}%`;
        document.getElementById('goodCount').textContent = dist.good;

        document.getElementById('fairBar').style.width = `${(dist.fair / total) * 100}%`;
        document.getElementById('fairCount').textContent = dist.fair;

        document.getElementById('poorBar').style.width = `${(dist.poor / total) * 100}%`;
        document.getElementById('poorCount').textContent = dist.poor;

        // Top missing skills
        const skillsHTML = stats.top_missing_skills.map(item => `
            <div class="skill-item">
                <span class="skill-name">${item.skill}</span>
                <div class="skill-bar-track">
                    <div class="skill-bar-fill" style="width: ${item.percentage}%"></div>
                </div>
                <span class="skill-percentage">${item.percentage}%</span>
            </div>
        `).join('');
        document.getElementById('topSkills').innerHTML = skillsHTML || '<p>No data yet</p>';

        // Job categories
        const categoriesHTML = Object.entries(stats.job_categories).map(([category, data]) => `
            <div class="category-item">
                <span class="category-name">${category}</span>
                <div class="category-bar-track">
                    <div class="category-bar-fill" style="width: ${data.percentage}%"></div>
                </div>
                <span class="category-count">${data.count} (${data.percentage}%)</span>
            </div>
        `).join('');
        document.getElementById('jobCategories').innerHTML = categoriesHTML || '<p>No data yet</p>';

    } catch (error) {
        console.error('Error loading analytics:', error);
        document.getElementById('statsContainer').innerHTML =
            '<div class="error-message">Unable to load analytics. Make sure the backend is running.</div>';
    }
}

document.addEventListener('DOMContentLoaded', loadAnalytics);
