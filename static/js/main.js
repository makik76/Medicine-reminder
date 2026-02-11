// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Animate elements on scroll
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, index) => {
        if (entry.isIntersecting) {
            setTimeout(() => {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }, index * 100);
        }
    });
}, observerOptions);

// Observe all feature cards and stat items
document.querySelectorAll('.feature-card, .stat-item, .reminder-card-large').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'all 0.6s ease';
    observer.observe(el);
});

// Medicine reminder interactions
document.querySelectorAll('.btn-take').forEach(btn => {
    btn.addEventListener('click', function () {
        const card = this.closest('.reminder-card-large');
        const statusBadge = card.querySelector('.reminder-status');

        // Update status
        statusBadge.textContent = '✓ Taken';
        statusBadge.className = 'reminder-status status-taken';

        // Add taken timestamp
        const details = card.querySelector('.medicine-details');
        const now = new Date();
        const timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

        let takenMsg = details.querySelector('.taken-message');
        if (!takenMsg) {
            takenMsg = document.createElement('p');
            takenMsg.className = 'taken-message';
            details.appendChild(takenMsg);
        }
        takenMsg.style.color = '#28a745';
        takenMsg.style.marginTop = '0.5rem';
        takenMsg.textContent = `Taken at ${timeStr}`;

        // Fade out the card
        card.style.opacity = '0.7';

        // Hide action buttons
        this.parentElement.style.display = 'none';

        // Show success animation
        showNotification('✓ Medicine marked as taken!', 'success');
    });
});

document.querySelectorAll('.btn-skip').forEach(btn => {
    btn.addEventListener('click', function () {
        const card = this.closest('.reminder-card-large');
        const statusBadge = card.querySelector('.reminder-status');

        // Update status
        statusBadge.textContent = 'Skipped';
        statusBadge.className = 'reminder-status status-missed';

        // Fade out the card
        card.style.opacity = '0.5';

        // Hide action buttons
        this.parentElement.style.display = 'none';

        showNotification('Reminder skipped', 'warning');
    });
});

// Form validation
const forms = document.querySelectorAll('form');
forms.forEach(form => {
    form.addEventListener('submit', function (e) {
        const passwordField = form.querySelector('input[name="password"]');
        const confirmField = form.querySelector('input[name="confirm_password"]');

        if (confirmField && passwordField) {
            if (passwordField.value !== confirmField.value) {
                e.preventDefault();
                showNotification('Passwords do not match!', 'error');
                return false;
            }

            if (passwordField.value.length < 6) {
                e.preventDefault();
                showNotification('Password must be at least 6 characters long!', 'error');
                return false;
            }
        }
    });
});

// Notification system
function showNotification(message, type = 'info') {
    // Remove existing notification
    const existing = document.querySelector('.notification');
    if (existing) {
        existing.remove();
    }

    // Create notification
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;

    // Style based on type
    const colors = {
        success: '#28a745',
        error: '#dc3545',
        warning: '#ffc107',
        info: '#667eea'
    };

    notification.style.cssText = `
        position: fixed;
        top: 90px;
        right: 20px;
        background: ${colors[type] || colors.info};
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideInRight 0.3s ease;
        font-weight: 600;
    `;

    document.body.appendChild(notification);

    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add slide animations to CSS dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Update date in dashboard
const dateElement = document.querySelector('.dashboard-header p');
if (dateElement && dateElement.textContent.includes('December')) {
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    const today = new Date();
    dateElement.textContent = today.toLocaleDateString('en-US', options);
}

console.log('MediCare+ initialized successfully!');
