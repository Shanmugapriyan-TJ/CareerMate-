const API_URL = "http://localhost:8000";

document.getElementById('generateBtn').addEventListener('click', async () => {
    const title = document.getElementById('projectTitle').value.trim();
    const description = document.getElementById('projectDesc').value.trim();
    const techInput = document.getElementById('projectTech').value.trim();
    const featuresInput = document.getElementById('projectFeatures').value.trim();
    const demoUrl = document.getElementById('demoUrl').value.trim();
    const githubUrl = document.getElementById('githubUrl').value.trim();

    if (!title || !description) {
        alert('Please fill in at least title and description');
        return;
    }

    const technologies = techInput ? techInput.split(',').map(t => t.trim()) : [];
    const features = featuresInput ? featuresInput.split(',').map(f => f.trim()) : [];

    const projectData = {
        title,
        description,
        technologies,
        features,
        demo_url: demoUrl,
        github_url: githubUrl
    };

    try {
        document.getElementById('generateBtn').disabled = true;
        document.getElementById('generateBtn').textContent = 'Generating...';

        const response = await fetch(`${API_URL}/api/projects/generate-readme`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(projectData)
        });

        const result = await response.json();

        if (result.success) {
            document.getElementById('readmeContent').textContent = result.readme;
            document.getElementById('readmeSection').classList.remove('hidden');
            document.getElementById('readmeSection').scrollIntoView({ behavior: 'smooth' });
        } else {
            alert('Failed to generate README: ' + result.error);
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        document.getElementById('generateBtn').disabled = false;
        document.getElementById('generateBtn').innerHTML = `
            Generate README
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
            </svg>
        `;
    }
});

document.getElementById('copyBtn').addEventListener('click', () => {
    const text = document.getElementById('readmeContent').textContent;
    navigator.clipboard.writeText(text).then(() => {
        const btn = document.getElementById('copyBtn');
        btn.textContent = '✅ Copied!';
        setTimeout(() => btn.textContent = 'Copy to Clipboard', 2000);
    });
});

/* =========================================
   2. LIVE MAGIC PREVIEW & 3D TILT
   ========================================= */
document.addEventListener('DOMContentLoaded', () => {
    const inputs = {
        title: document.getElementById('projectTitle'),
        desc: document.getElementById('projectDesc'),
        tech: document.getElementById('projectTech'),
        features: document.getElementById('projectFeatures')
    };

    const preview = {
        title: document.getElementById('previewTitle'),
        desc: document.getElementById('previewDesc'),
        tech: document.getElementById('previewTech'),
        features: document.getElementById('previewFeatures'),
        card: document.getElementById('projectPreviewCard')
    };

    // A. Live Text Updates
    if (inputs.title) {
        inputs.title.addEventListener('input', (e) => {
            preview.title.textContent = e.target.value || 'Your Project Title';
        });
    }

    if (inputs.desc) {
        inputs.desc.addEventListener('input', (e) => {
            preview.desc.textContent = e.target.value || 'Project description will appear here as you type...';
        });
    }

    // B. Smart Tech Pills
    if (inputs.tech) {
        inputs.tech.addEventListener('input', (e) => {
            const tags = e.target.value.split(',').map(t => t.trim()).filter(t => t.length > 0);
            preview.tech.innerHTML = ''; // Clear current

            if (tags.length === 0) {
                preview.tech.innerHTML = '<span class="tech-pill-empty" style="opacity: 0.4; font-style: italic;">No tech stack yet</span>';
                return;
            }

            tags.forEach(tag => {
                const span = document.createElement('span');
                span.className = 'tech-pill';
                span.textContent = tag;
                // Inline dynamic styling
                span.style.background = `rgba(26, 188, 254, 0.1)`;
                span.style.color = '#007EA7';
                span.style.border = '1px solid rgba(26, 188, 254, 0.3)';
                span.style.padding = '4px 12px';
                span.style.borderRadius = '50px';
                span.style.fontSize = '0.85rem';
                span.style.fontWeight = '600';
                span.style.display = 'inline-block';
                span.style.marginRight = '4px';
                span.style.marginBottom = '4px';
                // Animation
                span.style.animation = 'popIn 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards';
                preview.tech.appendChild(span);
            });
        });
    }

    // C. Features List
    if (inputs.features) {
        inputs.features.addEventListener('input', (e) => {
            const feats = e.target.value.split(',').map(f => f.trim()).filter(f => f.length > 0);
            preview.features.innerHTML = '';

            if (feats.length === 0) {
                preview.features.innerHTML = '<li>Features will list here...</li>';
                return;
            }

            feats.forEach(feat => {
                const li = document.createElement('li');
                li.textContent = feat;
                li.style.marginBottom = '0.5rem';
                li.style.animation = 'popIn 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards';
                preview.features.appendChild(li);
            });
        });
    }

    // D. 3D Holographic Tilt Effect
    if (preview.card) {
        preview.card.addEventListener('mousemove', (e) => {
            const rect = preview.card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            // Calculate rotation (max 10deg for subtle effect)
            const xRotation = -((y - rect.height / 2) / rect.height * 10);
            const yRotation = ((x - rect.width / 2) / rect.width * 10);

            // Apply transform
            preview.card.style.transform = `perspective(1000px) scale(1.02) rotateX(${xRotation}deg) rotateY(${yRotation}deg)`;

            // Add sheen effect
            const sheenX = (x / rect.width) * 100;
            const sheenY = (y / rect.height) * 100;
            preview.card.style.background = `
                radial-gradient(circle at ${sheenX}% ${sheenY}%, rgba(255,255,255,0.8), rgba(255,255,255,0.4))
            `;
        });

        preview.card.addEventListener('mouseleave', () => {
            // Reset
            preview.card.style.transform = 'perspective(1000px) scale(1) rotateX(0) rotateY(0)';
            preview.card.style.transition = 'transform 0.5s ease';
            preview.card.style.background = 'rgba(255, 255, 255, 0.9)'; // Reset background
        });

        preview.card.style.transition = 'transform 0.1s ease'; // Default fast transition
    }
});
// Reset Functionality
const resetBtn = document.getElementById('resetBtn');
if (resetBtn) {
    resetBtn.addEventListener('click', () => {
        // Clear Inputs
        document.getElementById('projectTitle').value = '';
        document.getElementById('projectDesc').value = '';
        document.getElementById('projectTech').value = '';
        document.getElementById('projectFeatures').value = '';
        document.getElementById('demoUrl').value = '';
        document.getElementById('githubUrl').value = '';

        // Reset Live Preview
        document.getElementById('previewTitle').textContent = 'Your Project Title';
        document.getElementById('previewDesc').textContent = 'Project description will appear here as you type...';

        // Reset Tech Pills
        const techContainer = document.getElementById('previewTech');
        techContainer.innerHTML = '<span class="tech-pill-empty" style="opacity: 0.4; font-style: italic;">No tech stack yet</span>';

        // Reset Features
        const featuresContainer = document.getElementById('previewFeatures');
        featuresContainer.innerHTML = '<li>Features will list here...</li>';

        // Add subtle animation to show reset happened
        const card = document.getElementById('projectPreviewCard');
        card.style.transform = 'scale(0.98)';
        setTimeout(() => card.style.transform = 'scale(1)', 150);
    });
}
