/**
 * dashboard.js — Dashboard Chart & Widget Logic
 * ================================================
 * Fetches data from the dashboard API endpoints and
 * renders interactive charts using Chart.js.
 */

document.addEventListener('DOMContentLoaded', () => {
    initDashboard();
});

async function initDashboard() {
    // Set Chart.js global defaults for dark theme
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
    Chart.defaults.font.family = "'Inter', sans-serif";

    // Fetch all data in parallel
    const [activityData, skillsData, insightsData] = await Promise.all([
        fetchJSON('/api/dashboard/activity'),
        fetchJSON('/api/dashboard/skills'),
        fetchJSON('/api/dashboard/career-insights'),
    ]);

    renderActivityChart(activityData);
    renderSkillsChart(skillsData);
    renderCareerInsights(insightsData);
    animateStatCards();
}

/**
 * Fetch JSON from an API endpoint with error handling.
 */
async function fetchJSON(url) {
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return await response.json();
    } catch (error) {
        console.warn(`Failed to fetch ${url}:`, error);
        return null;
    }
}

/**
 * Render the activity timeline bar chart.
 */
function renderActivityChart(data) {
    const canvas = document.getElementById('activityChart');
    if (!canvas || !data) return;

    // Show only last 14 days for readability
    const labels = (data.labels || []).slice(-14).map(d => {
        const date = new Date(d);
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });
    const values = (data.data || []).slice(-14);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Messages',
                data: values,
                backgroundColor: createGradient(canvas, 'rgba(99, 102, 241, 0.6)', 'rgba(139, 92, 246, 0.6)'),
                borderColor: 'rgba(99, 102, 241, 0.8)',
                borderWidth: 1,
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.9)',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: { weight: '600' },
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { stepSize: 1, font: { size: 11 } },
                    grid: { color: 'rgba(255,255,255,0.04)' }
                },
                x: {
                    ticks: { font: { size: 11 } },
                    grid: { display: false }
                }
            }
        }
    });
}

/**
 * Render the skills distribution doughnut chart.
 */
function renderSkillsChart(data) {
    const canvas = document.getElementById('skillsChart');
    if (!canvas || !data) return;

    const labels = data.labels || ['No Skills Yet'];
    const values = data.data || [1];

    const colors = [
        'rgba(99, 102, 241, 0.8)',
        'rgba(139, 92, 246, 0.8)',
        'rgba(168, 85, 247, 0.8)',
        'rgba(59, 130, 246, 0.8)',
        'rgba(16, 185, 129, 0.8)',
        'rgba(245, 158, 11, 0.8)',
        'rgba(239, 68, 68, 0.8)',
    ];

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: colors.slice(0, labels.length),
                borderColor: 'rgba(10, 14, 26, 0.8)',
                borderWidth: 3,
                hoverOffset: 8,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 16,
                        usePointStyle: true,
                        pointStyleWidth: 10,
                        font: { size: 12 }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.9)',
                    padding: 12,
                    cornerRadius: 8,
                }
            }
        }
    });
}

/**
 * Render career insight cards dynamically.
 */
function renderCareerInsights(data) {
    const grid = document.getElementById('insights-grid');
    if (!grid || !data || !data.profiles || data.profiles.length === 0) return;

    grid.innerHTML = data.profiles.map(profile => `
        <div class="glass-card" style="padding: 1.5rem;">
            <h3 style="font-size: 1.1rem; font-weight: 700; margin-bottom: 0.5rem;">
                ${escapeHtml(profile.title)}
            </h3>
            <p style="color: var(--text-secondary); font-size: 0.875rem; margin-bottom: 1rem;">
                ${profile.current_role ? escapeHtml(profile.current_role) : 'No current role set'}
            </p>
            <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--text-muted);">
                <span>Match: <strong style="color: var(--accent-primary);">${profile.match_score}%</strong></span>
                <span>${profile.skills_count} skill${profile.skills_count !== 1 ? 's' : ''}</span>
            </div>
        </div>
    `).join('');
}

/**
 * Animate stat card values with a counting effect.
 */
function animateStatCards() {
    document.querySelectorAll('.stat-value').forEach(el => {
        const target = parseInt(el.textContent, 10);
        if (isNaN(target) || target === 0) return;

        let current = 0;
        const step = Math.max(1, Math.ceil(target / 30));
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            el.textContent = current.toLocaleString();
        }, 30);
    });
}

/**
 * Create a vertical gradient for chart backgrounds.
 */
function createGradient(canvas, colorTop, colorBottom) {
    const ctx = canvas.getContext('2d');
    const gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
    gradient.addColorStop(0, colorTop);
    gradient.addColorStop(1, colorBottom);
    return gradient;
}

/**
 * Escape HTML to prevent XSS.
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
