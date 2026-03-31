document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('recommendation-form');
    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('span');
    const btnIcon = submitBtn.querySelector('i');
    const loader = document.getElementById('btn-loader');
    
    const heroState = document.getElementById('hero-state');
    const resultsHeader = document.getElementById('results-header');
    const cardsContainer = document.getElementById('cards-container');
    const countBadge = document.getElementById('count-badge');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // UI Loading State
        btnText.style.display = 'none';
        btnIcon.style.display = 'none';
        loader.style.display = 'block';
        submitBtn.disabled = true;

        // Gather data
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch('/api/recommend', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            // Simulate slight delay for "Processing logic" feel
            setTimeout(() => {
                renderResults(result.recommendations, result.total_filtered);
                
                // Reset Button State
                btnText.style.display = 'block';
                btnIcon.style.display = 'block';
                loader.style.display = 'none';
                submitBtn.disabled = false;
            }, 800);

        } catch (error) {
            console.error('Error fetching recommendations:', error);
            alert('Something went wrong calculating recommendations.');
            submitBtn.disabled = false;
            loader.style.display = 'none';
            btnText.style.display = 'block';
            btnIcon.style.display = 'block';
        }
    });

    function renderResults(courses, totalFiltered) {
        heroState.style.display = 'none';
        cardsContainer.innerHTML = '';
        
        if (courses.length === 0) {
            resultsHeader.style.display = 'flex';
            countBadge.textContent = 'Found 0 courses';
            countBadge.className = 'badge badge-warning';
            countBadge.style.background = 'rgba(245, 158, 11, 0.15)';
            countBadge.style.color = 'var(--warning)';
            countBadge.style.borderColor = 'rgba(245, 158, 11, 0.3)';
            cardsContainer.innerHTML = `
                <div class="glass-panel" style="text-align: center; padding: 4rem 2rem;">
                    <i class="fa-solid fa-ghost" style="font-size: 3rem; color: var(--text-muted); margin-bottom: 1rem;"></i>
                    <h3>No exact matches found</h3>
                    <p style="color: var(--text-muted); margin-top: 0.5rem;">Try loosening your strict constraints like the "Budget: Free" requirement to see more options.</p>
                </div>
            `;
            return;
        }

        resultsHeader.style.display = 'flex';
        countBadge.textContent = `Top ${courses.length} / ${totalFiltered} Filtered`;
        countBadge.className = 'badge badge-success';
        countBadge.style.background = '';
        countBadge.style.color = '';
        countBadge.style.borderColor = '';

        courses.forEach((course, index) => {
            const card = document.createElement('div');
            card.className = 'course-card';
            // Staggered animation delay
            card.style.animationDelay = `${index * 0.12}s`;

            // Determine score color
            let scoreColor = 'var(--success)';
            if (course.match_score < 70) scoreColor = 'var(--warning)';
            if (course.match_score > 90) scoreColor = '#34d399';

            // Generate Reasoning Badges
            const reasoningHTML = course.reasons && course.reasons.length > 0 
                ? `<div class="reasoning-container">
                    ${course.reasons.map(r => `<span class="reason-badge"><i class="fa-solid fa-check"></i> ${r}</span>`).join('')}
                   </div>`
                : '';

            card.innerHTML = `
                <div class="card-content">
                    <div class="card-top">
                        <div>
                            <h3 class="course-title">${course.title}</h3>
                            <div class="course-platform">
                                <i class="fa-solid fa-graduation-cap"></i> ${course.platform}
                            </div>
                        </div>
                        <div class="match-score">
                            <span class="score-value" style="color: ${scoreColor}">${course.match_score}<span style="font-size:1rem;">%</span></span>
                            <span class="score-label">Match</span>
                        </div>
                    </div>

                    ${reasoningHTML}

                    <div class="card-meta">
                        <div class="meta-item" title="Skill Level">
                            <i class="fa-solid fa-layer-group"></i> ${course.level}
                        </div>
                        <div class="meta-item" title="Duration">
                            <i class="fa-regular fa-clock"></i> ${course.duration_hours}h
                        </div>
                        <div class="meta-item" title="Price">
                            <i class="fa-solid fa-wallet"></i> ${course.price_type}
                        </div>
                        <div class="meta-item" title="Rating">
                            <i class="fa-solid fa-star" style="color: #fbbf24;"></i> ${course.rating}/5.0
                        </div>
                    </div>

                    <div class="card-skills">
                        ${course.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
                    </div>

                    <div class="card-footer">
                        <div class="ai-tooltip">
                            <i class="fa-solid fa-wand-magic-sparkles"></i> AI Curated Result
                        </div>
                        <a href="${course.link}" target="_blank" class="btn-link">
                            View Course <i class="fa-solid fa-arrow-right"></i>
                        </a>
                    </div>
                </div>
            `;

            cardsContainer.appendChild(card);
        });
    }

    // Add glowing hover effect tracking for premium cards
    document.addEventListener("mousemove", e => {
        document.querySelectorAll(".course-card").forEach(card => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            card.style.setProperty("--mouse-x", `${x}px`);
            card.style.setProperty("--mouse-y", `${y}px`);
        });
    });
});
