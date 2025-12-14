/* Dark Mode Logic */
document.addEventListener('DOMContentLoaded', () => {
    const htmlElement = document.documentElement;

    // Check local storage or system preference
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

    // Initialize Theme
    if (savedTheme === 'dark' || (!savedTheme && systemPrefersDark)) {
        htmlElement.setAttribute('data-theme', 'dark');
        updateAllIcons(true);
    } else {
        updateAllIcons(false);
    }

    // Event Delegation for robustness (handles button being moved/dynamic)
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('#themeToggleBtn');
        if (btn) {
            const currentTheme = htmlElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

            htmlElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateAllIcons(newTheme === 'dark');
        }
    });

    function updateAllIcons(isDark) {
        // Since we might have moved the button, query it fresh
        const btn = document.getElementById('themeToggleBtn');
        if (!btn) return;

        if (isDark) {
            btn.innerHTML = `
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
                </svg>
                <span style="font-size: 0.9rem;">Dark Mode</span>
            `;
            btn.style.color = '#A259FF';
            btn.style.background = 'rgba(0,0,0,0.2)'; // More visible bg for active state
        } else {
            btn.innerHTML = `
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="5"></circle>
                    <line x1="12" y1="1" x2="12" y2="3"></line>
                    <line x1="12" y1="21" x2="12" y2="23"></line>
                    <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
                    <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
                    <line x1="1" y1="12" x2="3" y2="12"></line>
                    <line x1="21" y1="12" x2="23" y2="12"></line>
                    <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
                    <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
                </svg>
                <span style="font-size: 0.9rem;">Light Mode</span>
            `;
            btn.style.color = 'var(--text-secondary)';
            btn.style.background = 'rgba(255,255,255,0.5)';
        }
    }
});
