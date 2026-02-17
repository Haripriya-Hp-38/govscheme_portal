/**
 * GovScheme Portal - JavaScript (Flask API Integration)
 * Handles form validation, API calls, and dynamic updates
 */

// Global configuration
const CONFIG = {
    apiBaseUrl: window.location.origin,  // Same origin as Flask server
    apiEndpoints: {
        register: '/api/register',
        login: '/api/login',
        logout: '/api/logout',
        schemesList: '/api/schemes/list',
        schemesApply: '/api/schemes/apply',
        applicationsList: '/api/applications/list',
        applicationsDetails: '/api/applications/details',
        profileGet: '/api/profile/get',
        profileUpdate: '/api/profile/update',
        testDatabase: '/api/test/database'
    }
};

// ================================
// API HELPER FUNCTIONS
// ================================

/**
 * Make API call to Flask backend
 */
async function apiCall(endpoint, data = {}) {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}${endpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();
        return result;
    } catch (error) {
        console.error('API Error:', error);
        return {
            success: false,
            error: 'Network error. Please check your connection.'
        };
    }
}

/**
 * Make GET API call
 */
async function apiCallGet(endpoint) {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}${endpoint}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const result = await response.json();
        return result;
    } catch (error) {
        console.error('API Error:', error);
        return {
            success: false,
            error: 'Network error. Please check your connection.'
        };
    }
}

// ================================
// SESSION MANAGEMENT
// ================================

const UserSession = {
    setUser: function (userData) {
        localStorage.setItem('govscheme_user', JSON.stringify(userData));
        localStorage.setItem('govscheme_login_time', new Date().toISOString());
    },

    getUser: function () {
        const userData = localStorage.getItem('govscheme_user');
        return userData ? JSON.parse(userData) : null;
    },

    isLoggedIn: function () {
        return this.getUser() !== null;
    },

    logout: function () {
        localStorage.removeItem('govscheme_user');
        localStorage.removeItem('govscheme_login_time');
    },

    requireLogin: function () {
        if (!this.isLoggedIn()) {
            window.location.href = 'login.html';
            return false;
        }
        return true;
    }
};

// ================================
// FORM VALIDATION
// ================================

const FormValidator = {
    validateEmail: function (email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    },

    validatePhone: function (phone) {
        const phoneRegex = /^[6-9][0-9]{9}$/;
        return phoneRegex.test(phone);
    },

    validatePassword: function (password) {
        return password.length >= 6;
    },

    validateDOB: function (dob) {
        const birthDate = new Date(dob);
        const today = new Date();
        const age = today.getFullYear() - birthDate.getFullYear();
        return age >= 10 && age <= 120;
    }
};

// ================================
// UI HELPERS
// ================================

const UI = {
    showAlert: function (message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        alertDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
            color: white;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 10000;
            animation: slideIn 0.3s ease-out;
        `;

        document.body.appendChild(alertDiv);

        setTimeout(() => {
            alertDiv.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => alertDiv.remove(), 300);
        }, 3000);
    },

    showLoading: function (element) {
        const originalText = element.textContent;
        element.textContent = 'Loading...';
        element.disabled = true;
        return originalText;
    },

    hideLoading: function (element, originalText) {
        element.textContent = originalText;
        element.disabled = false;
    }
};

// ================================
// REGISTRATION PAGE
// ================================

if (document.getElementById('registration-form')) {
    const form = document.getElementById('registration-form');

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = UI.showLoading(submitBtn);

        // Get form data
        const formData = {
            full_name: document.getElementById('full_name').value,
            email: document.getElementById('email').value,
            password: document.getElementById('password').value,
            phone: document.getElementById('phone').value,
            dob: document.getElementById('dob').value,
            gender: document.getElementById('gender').value,
            address: document.getElementById('address').value
        };

        // Validate
        if (!FormValidator.validateEmail(formData.email)) {
            UI.showAlert('Please enter a valid email address', 'error');
            UI.hideLoading(submitBtn, originalText);
            return;
        }

        if (!FormValidator.validatePhone(formData.phone)) {
            UI.showAlert('Please enter a valid 10-digit mobile number', 'error');
            UI.hideLoading(submitBtn, originalText);
            return;
        }

        if (!FormValidator.validatePassword(formData.password)) {
            UI.showAlert('Password must be at least 6 characters', 'error');
            UI.hideLoading(submitBtn, originalText);
            return;
        }

        if (!FormValidator.validateDOB(formData.dob)) {
            UI.showAlert('Please enter a valid date of birth', 'error');
            UI.hideLoading(submitBtn, originalText);
            return;
        }

        // Call API
        const result = await apiCall(CONFIG.apiEndpoints.register, formData);

        UI.hideLoading(submitBtn, originalText);

        if (result.success) {
            UI.showAlert('Registration successful! Redirecting to login...', 'success');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 2000);
        } else {
            UI.showAlert(result.error || 'Registration failed', 'error');
        }
    });
}

// ================================
// LOGIN PAGE
// ================================

if (document.getElementById('login-form')) {
    const form = document.getElementById('login-form');

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = UI.showLoading(submitBtn);

        const formData = {
            email: document.getElementById('email').value,
            password: document.getElementById('password').value
        };

        const result = await apiCall(CONFIG.apiEndpoints.login, formData);

        UI.hideLoading(submitBtn, originalText);

        if (result.success) {
            UserSession.setUser(result.user);
            UI.showAlert('Login successful!', 'success');
            setTimeout(() => {
                window.location.href = 'apply_scheme.html';
            }, 1000);
        } else {
            UI.showAlert(result.error || 'Login failed', 'error');
        }
    });
}

// ================================
// APPLY SCHEME PAGE
// ================================

if (document.getElementById('schemes-container')) {
    // Check login
    if (!UserSession.requireLogin()) {
        // Will redirect to login if not logged in
    } else {
        loadSchemes();
    }
}

async function loadSchemes() {
    const container = document.getElementById('schemes-container');
    const user = UserSession.getUser();

    if (!user) {
        window.location.href = 'login.html';
        return;
    }

    container.innerHTML = '<div class="spinner"></div>';

    const result = await apiCall(CONFIG.apiEndpoints.schemesList, {
        user_id: user.id
    });

    if (result.success && result.schemes) {
        if (result.schemes.length === 0) {
            container.innerHTML = `
                <div class="card text-center">
                    <div style="font-size: 4rem; margin-bottom: 1rem;">📋</div>
                    <h3>No Schemes Available</h3>
                    <p class="text-secondary">There are no schemes matching your profile at the moment.</p>
                </div>
            `;
            return;
        }

        let html = '<div class="schemes-grid">';

        result.schemes.forEach(scheme => {
            html += `
                <div class="scheme-card">
                    <div class="scheme-header">
                        <h3>${scheme.name}</h3>
                        <span class="scheme-category">${scheme.category}</span>
                    </div>
                    <p class="scheme-description">${scheme.description}</p>
                    <div class="scheme-eligibility">
                        <strong>Eligibility:</strong> ${scheme.eligibility}
                    </div>
                    <div class="scheme-age">
                        <strong>Age Range:</strong> ${scheme.min_age} - ${scheme.max_age} years
                    </div>
                    ${scheme.application_deadline ? `
                        <div class="scheme-deadline">
                            <strong>Deadline:</strong> ${new Date(scheme.application_deadline).toLocaleDateString()}
                        </div>
                    ` : ''}
                    <button 
                        class="btn btn-primary btn-full mt-3" 
                        onclick="applyForScheme(${scheme.id}, '${scheme.name}')"
                    >
                        Apply Now
                    </button>
                </div>
            `;
        });

        html += '</div>';
        container.innerHTML = html;
    } else {
        container.innerHTML = `
            <div class="alert alert-error">
                ${result.error || 'Failed to load schemes'}
            </div>
        `;
    }
}

async function applyForScheme(schemeId, schemeName) {
    const user = UserSession.getUser();

    if (!confirm(`Apply for "${schemeName}"?`)) {
        return;
    }

    const result = await apiCall(CONFIG.apiEndpoints.schemesApply, {
        user_id: user.id,
        scheme_id: schemeId
    });

    if (result.success) {
        UI.showAlert('Application submitted successfully!', 'success');
        // Reload schemes to update UI
        loadSchemes();
    } else {
        UI.showAlert(result.error || 'Application failed', 'error');
    }
}

// ================================
// TRACK STATUS PAGE
// ================================

if (document.getElementById('applications-container')) {
    if (!UserSession.requireLogin()) {
        // Will redirect to login
    } else {
        loadApplications();
    }
}

async function loadApplications() {
    const container = document.getElementById('applications-container');
    const user = UserSession.getUser();

    if (!user) {
        window.location.href = 'login.html';
        return;
    }

    container.innerHTML = '<div class="spinner"></div>';

    const result = await apiCall(CONFIG.apiEndpoints.applicationsList, {
        user_id: user.id
    });

    if (result.success && result.applications) {
        if (result.applications.length === 0) {
            document.getElementById('no-applications-message').style.display = 'block';
            container.innerHTML = '';
            return;
        }

        let html = `
            <table style="width: 100%;">
                <thead>
                    <tr>
                        <th>Scheme Name</th>
                        <th>Category</th>
                        <th>Applied On</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
        `;

        result.applications.forEach(app => {
            const statusClass = `status-${app.status.toLowerCase().replace(' ', '-')}`;
            html += `
                <tr>
                    <td><strong>${app.scheme_name}</strong></td>
                    <td>${app.scheme_category}</td>
                    <td>${new Date(app.applied_on).toLocaleDateString()}</td>
                    <td><span class="status-badge ${statusClass}">${app.status}</span></td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        container.innerHTML = html;
    } else {
        container.innerHTML = `
            <div class="alert alert-error">
                ${result.error || 'Failed to load applications'}
            </div>
        `;
    }
}

// ================================
// PROFILE PAGE
// ================================

if (document.getElementById('profile-form')) {
    if (!UserSession.requireLogin()) {
        // Will redirect to login
    } else {
        loadProfile();
    }
}

async function loadProfile() {
    const user = UserSession.getUser();

    if (!user) {
        window.location.href = 'login.html';
        return;
    }

    const result = await apiCall(CONFIG.apiEndpoints.profileGet, {
        user_id: user.id
    });

    if (result.success && result.user) {
        const userData = result.user;

        // Update profile header
        document.getElementById('profile-name').textContent = userData.full_name;
        document.getElementById('profile-age').textContent = `Age: ${userData.age} years`;
        document.getElementById('profile-avatar').textContent = userData.full_name.charAt(0).toUpperCase();

        // Fill form
        document.getElementById('full_name').value = userData.full_name;
        document.getElementById('email').value = userData.email;
        document.getElementById('phone').value = userData.phone;
        document.getElementById('dob').value = userData.dob;
        document.getElementById('gender').value = userData.gender;
        document.getElementById('address').value = userData.address;

        // Update statistics if available
        if (result.statistics) {
            document.getElementById('stat-applications').textContent = result.statistics.total_applications || 0;
            document.getElementById('stat-approved').textContent = result.statistics.approved_applications || 0;
            document.getElementById('stat-pending').textContent = result.statistics.pending_applications || 0;
        }
    }

    // Handle form submission
    const form = document.getElementById('profile-form');
    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = UI.showLoading(submitBtn);

        const formData = {
            user_id: user.id,
            full_name: document.getElementById('full_name').value,
            phone: document.getElementById('phone').value,
            address: document.getElementById('address').value
        };

        const updateResult = await apiCall(CONFIG.apiEndpoints.profileUpdate, formData);

        UI.hideLoading(submitBtn, originalText);

        if (updateResult.success) {
            UI.showAlert('Profile updated successfully!', 'success');
            // Update session
            user.full_name = formData.full_name;
            UserSession.setUser(user);
        } else {
            UI.showAlert(updateResult.error || 'Update failed', 'error');
        }
    });
}

// ================================
// NAVIGATION HELPER
// ================================

const NavigationHelper = {
    logout: function () {
        if (confirm('Are you sure you want to logout?')) {
            apiCall(CONFIG.apiEndpoints.logout, {});
            UserSession.logout();
            UI.showAlert('Logged out successfully', 'success');
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        }
    }
};

// ================================
// ADD CSS ANIMATIONS
// ================================

const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .spinner {
        border: 4px solid rgba(255, 255, 255, 0.3);
        border-top: 4px solid var(--primary-color);
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
        margin: 2rem auto;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .schemes-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 2rem;
        margin-top: 2rem;
    }
    
    .scheme-card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .scheme-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
    }
    
    .scheme-header {
        display: flex;
        justify-content: space-between;
        align-items: start;
        margin-bottom: 1rem;
    }
    
    .scheme-category {
        background: var(--accent-color);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
    }
    
    .scheme-description {
        color: var(--text-secondary);
        margin-bottom: 1rem;
        line-height: 1.6;
    }
    
    .scheme-eligibility,
    .scheme-age,
    .scheme-deadline {
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }
    
    table {
        border-collapse: collapse;
    }
    
    table th,
    table td {
        padding: 1rem;
        text-align: left;
        border-bottom: 1px solid var(--border-color);
    }
    
    table th {
        background: var(--bg-tertiary);
        font-weight: 600;
    }
    
    table tr:hover {
        background: var(--bg-tertiary);
    }
`;
document.head.appendChild(style);

console.log('🏛️ GovScheme Portal - JavaScript Loaded with Flask API Integration');
