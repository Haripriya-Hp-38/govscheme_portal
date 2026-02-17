/**
 * GovScheme Portal - Admin JavaScript
 * Handles admin authentication and dashboard functionality
 */

// Admin Configuration
const ADMIN_CONFIG = {
    apiBaseUrl: window.location.origin,
    endpoints: {
        adminLogin: '/api/admin/login',
        adminLogout: '/api/admin/logout',
        getStats: '/api/admin/stats',
        getAllUsers: '/api/admin/users',
        getAllSchemes: '/api/admin/schemes',
        getAllApplications: '/api/admin/applications',
        updateApplicationStatus: '/api/admin/applications/update-status',
        addScheme: '/api/admin/schemes/add',
        updateScheme: '/api/admin/schemes/update',
        deleteScheme: '/api/admin/schemes/delete',
        fetchSchemesAPI: '/api/admin/fetch-schemes',
        updateAges: '/api/admin/update-ages',
        sendNotifications: '/api/admin/send-notifications',
        testDatabase: '/api/test/database'
    }
};

// ================================
// ADMIN AUTHENTICATION
// ================================

const AdminAuth = {
    setAdmin: function (adminData) {
        localStorage.setItem('govscheme_admin', JSON.stringify(adminData));
        localStorage.setItem('govscheme_admin_login_time', new Date().toISOString());
    },

    getAdmin: function () {
        const adminData = localStorage.getItem('govscheme_admin');
        return adminData ? JSON.parse(adminData) : null;
    },

    isLoggedIn: function () {
        return this.getAdmin() !== null;
    },

    logout: function () {
        if (confirm('Are you sure you want to logout?')) {
            fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.adminLogout}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            localStorage.removeItem('govscheme_admin');
            localStorage.removeItem('govscheme_admin_login_time');
            UI.showAlert('Logged out successfully', 'success');
            setTimeout(() => {
                window.location.href = 'admin_login.html';
            }, 1000);
        }
    },

    requireLogin: function () {
        if (!this.isLoggedIn()) {
            window.location.href = 'admin_login.html';
            return false;
        }
        return true;
    }
};

// ================================
// ADMIN LOGIN PAGE
// ================================

if (document.getElementById('admin-login-form')) {
    const form = document.getElementById('admin-login-form');

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = UI.showLoading(submitBtn);

        const formData = {
            username: document.getElementById('admin-username').value,
            password: document.getElementById('admin-password').value
        };

        const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.adminLogin}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        }).then(res => res.json()).catch(err => ({ success: false, error: err.message }));

        UI.hideLoading(submitBtn, originalText);

        if (result.success) {
            AdminAuth.setAdmin(result.admin);
            UI.showAlert('Login successful!', 'success');
            setTimeout(() => {
                window.location.href = 'admin_dashboard.html';
            }, 1000);
        } else {
            UI.showAlert(result.error || 'Login failed', 'error');
        }
    });
}

// ================================
// ADMIN DASHBOARD
// ================================

const AdminDashboard = {
    currentTab: 'users',
    usersData: [],

    init: function () {
        if (!AdminAuth.requireLogin()) return;

        this.loadStats();
        this.loadUsers();
    },

    switchTab: function (tabName) {
        // Update menu items
        document.querySelectorAll('.menu-item').forEach(item => {
            item.classList.remove('active');
        });
        document.getElementById(`menu-${tabName}`).classList.add('active');

        // Update tab panels
        document.querySelectorAll('.tab-panel').forEach(panel => {
            panel.classList.remove('active');
        });
        document.getElementById(`${tabName}-tab`).classList.add('active');

        this.currentTab = tabName;

        // Load data for the tab
        switch (tabName) {
            case 'users':
                this.loadUsers();
                break;
            case 'schemes':
                this.loadSchemes();
                break;
            case 'applications':
                this.loadApplications();
                break;
            case 'tools':
                // Tools don't need initial load
                break;
        }
    },

    async loadStats() {
        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.getStats}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success) {
                document.getElementById('total-users').textContent = result.stats.total_users || 0;
                document.getElementById('total-schemes').textContent = result.stats.total_schemes || 0;
                document.getElementById('total-applications').textContent = result.stats.total_applications || 0;
                document.getElementById('pending-applications').textContent = result.stats.pending_applications || 0;
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    },

    async loadUsers() {
        const container = document.getElementById('admin-users-container');
        container.innerHTML = '<div class="spinner"></div>';

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.getAllUsers}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success && result.users) {
                this.usersData = result.users;
                this.renderUsers(this.usersData);
            } else {
                container.innerHTML = '<p class="text-secondary">No users found</p>';
            }
        } catch (error) {
            container.innerHTML = `<div class="alert alert-error">Error loading users: ${error.message}</div>`;
        }
    },

    renderUsers(users) {
        const container = document.getElementById('admin-users-container');
        if (!users || users.length === 0) {
            container.innerHTML = '<p class="text-secondary" style="padding: 20px;">No matching users found</p>';
            return;
        }

        let html = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Phone</th>
                        <th>Age</th>
                        <th>Status</th>
                        <th>Registered</th>
                    </tr>
                </thead>
                <tbody>
        `;

        users.forEach(user => {
            const statusClass = user.status === 'Active' ? 'status-approved' : 'status-rejected';
            html += `
                <tr>
                    <td>${user.id}</td>
                    <td><strong>${user.full_name}</strong></td>
                    <td>${user.email}</td>
                    <td>${user.phone}</td>
                    <td>${user.age} yrs</td>
                    <td><span class="status-badge ${statusClass}">${user.status || 'Active'}</span></td>
                    <td>${new Date(user.created_at).toLocaleDateString()}</td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        container.innerHTML = html;
    },

    filterUsers() {
        const searchTerm = document.getElementById('user-search').value.toLowerCase();
        const statusFilter = document.getElementById('user-status-filter').value;

        const filtered = this.usersData.filter(user => {
            const matchesSearch = user.full_name.toLowerCase().includes(searchTerm) ||
                user.email.toLowerCase().includes(searchTerm) ||
                user.phone.includes(searchTerm);

            const matchesStatus = statusFilter === 'all' || user.status === statusFilter;

            return matchesSearch && matchesStatus;
        });

        this.renderUsers(filtered);
    },

    async loadSchemes() {
        const container = document.getElementById('admin-schemes-container');
        container.innerHTML = '<div class="spinner"></div>';

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.getAllSchemes}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success && result.schemes) {
                let html = `
                    <table class="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Name</th>
                                <th>Category</th>
                                <th>Age Range</th>
                                <th>Applications</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                `;

                result.schemes.forEach(scheme => {
                    html += `
                        <tr>
                            <td>${scheme.id}</td>
                            <td><strong>${scheme.name}</strong></td>
                            <td><span class="scheme-category">${scheme.category}</span></td>
                            <td>${scheme.min_age} - ${scheme.max_age} years</td>
                            <td>${scheme.application_count || 0}</td>
                            <td>
                                <button class="btn btn-sm btn-secondary" onclick="AdminDashboard.editScheme(${scheme.id})">
                                    Edit
                                </button>
                            </td>
                        </tr>
                    `;
                });

                html += '</tbody></table>';
                container.innerHTML = html;
            } else {
                container.innerHTML = '<p class="text-secondary">No schemes found</p>';
            }
        } catch (error) {
            container.innerHTML = `<div class="alert alert-error">Error loading schemes: ${error.message}</div>`;
        }
    },

    async loadApplications() {
        const container = document.getElementById('admin-applications-container');
        container.innerHTML = '<div class="spinner"></div>';

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.getAllApplications}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success && result.applications) {
                let html = `
                    <table class="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>User</th>
                                <th>Scheme</th>
                                <th>Applied On</th>
                                <th>Status</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                `;

                result.applications.forEach(app => {
                    const statusClass = `status-${app.status.toLowerCase().replace(' ', '-')}`;
                    html += `
                        <tr>
                            <td>${app.id}</td>
                            <td>${app.user_name}<br><small>${app.user_email}</small></td>
                            <td><strong>${app.scheme_name}</strong></td>
                            <td>${new Date(app.applied_on).toLocaleDateString()}</td>
                            <td><span class="status-badge ${statusClass}">${app.status}</span></td>
                            <td>
                                <select onchange="AdminDashboard.updateStatus(${app.id}, this.value)" class="form-select" style="width: auto;">
                                    <option value="">Change Status...</option>
                                    <option value="Pending">Pending</option>
                                    <option value="Under Review">Under Review</option>
                                    <option value="Approved">Approved</option>
                                    <option value="Rejected">Rejected</option>
                                </select>
                            </td>
                        </tr>
                    `;
                });

                html += '</tbody></table>';
                container.innerHTML = html;
            } else {
                container.innerHTML = '<p class="text-secondary">No applications found</p>';
            }
        } catch (error) {
            container.innerHTML = `<div class="alert alert-error">Error loading applications: ${error.message}</div>`;
        }
    },

    async updateStatus(applicationId, newStatus) {
        if (!newStatus) return;

        if (!confirm(`Update application status to "${newStatus}"?`)) {
            return;
        }

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.updateApplicationStatus}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    application_id: applicationId,
                    status: newStatus
                })
            }).then(res => res.json());

            if (result.success) {
                UI.showAlert('Status updated successfully', 'success');
                this.loadApplications();
                this.loadStats();
            } else {
                UI.showAlert(result.error || 'Update failed', 'error');
            }
        } catch (error) {
            UI.showAlert('Error updating status: ' + error.message, 'error');
        }
    },

    async fetchSchemes() {
        if (!confirm('Fetch latest schemes from API? This may take a moment.')) {
            return;
        }

        this.logActivity('Fetching schemes from API...');

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.fetchSchemesAPI}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ api_type: 'mock' })
            }).then(res => res.json());

            if (result.success) {
                UI.showAlert(`Success! Fetched ${result.fetched_count || 0} schemes`, 'success');
                this.logActivity(`Fetched ${result.fetched_count || 0} schemes from API`);
                this.loadStats();
                this.loadSchemes();
            } else {
                UI.showAlert(result.error || 'Failed to fetch schemes', 'error');
                this.logActivity('Failed to fetch schemes: ' + result.error);
            }
        } catch (error) {
            UI.showAlert('Error: ' + error.message, 'error');
            this.logActivity('Error fetching schemes: ' + error.message);
        }
    },

    async updateAges() {
        if (!confirm('Update ages for all users?')) {
            return;
        }

        this.logActivity('Updating user ages...');

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.updateAges}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success) {
                UI.showAlert(`Updated ages for ${result.updated_count || 0} users`, 'success');
                this.logActivity(`Updated ${result.updated_count || 0} user ages`);
                this.loadUsers();
            } else {
                UI.showAlert(result.error || 'Update failed', 'error');
                this.logActivity('Failed to update ages: ' + result.error);
            }
        } catch (error) {
            UI.showAlert('Error: ' + error.message, 'error');
            this.logActivity('Error updating ages: ' + error.message);
        }
    },

    async sendNotifications() {
        if (!confirm('Send WhatsApp notifications to eligible users?')) {
            return;
        }

        this.logActivity('Sending notifications...');

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.sendNotifications}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(res => res.json());

            if (result.success) {
                UI.showAlert(`Sent ${result.sent_count || 0} notifications`, 'success');
                this.logActivity(`Sent ${result.sent_count || 0} WhatsApp notifications`);
            } else {
                UI.showAlert(result.error || 'Failed to send notifications', 'error');
                this.logActivity('Failed to send notifications: ' + result.error);
            }
        } catch (error) {
            UI.showAlert('Error: ' + error.message, 'error');
            this.logActivity('Error sending notifications: ' + error.message);
        }
    },

    async testDatabase() {
        this.logActivity('Testing database connection...');

        try {
            const result = await fetch(`${ADMIN_CONFIG.apiBaseUrl}${ADMIN_CONFIG.endpoints.testDatabase}`, {
                method: 'GET'
            }).then(res => res.json());

            if (result.success) {
                const info = `
                    <div class="alert alert-success">
                        <strong>✓ Database Connected</strong><br>
                        Users: ${result.users}<br>
                        Schemes: ${result.schemes}<br>
                        Applications: ${result.applications}
                    </div>
                `;
                document.getElementById('db-info').innerHTML = info;
                this.logActivity('Database connection successful');
            } else {
                document.getElementById('db-info').innerHTML = `
                    <div class="alert alert-error">
                        ✗ Database Error: ${result.error}
                    </div>
                `;
                this.logActivity('Database connection failed: ' + result.error);
            }
        } catch (error) {
            document.getElementById('db-info').innerHTML = `
                <div class="alert alert-error">
                    ✗ Error: ${error.message}
                </div>
            `;
            this.logActivity('Database test error: ' + error.message);
        }
    },

    logActivity(message) {
        const logContainer = document.getElementById('activity-log');
        if (!logContainer) return;

        const timestamp = new Date().toLocaleTimeString();
        const logEntry = document.createElement('div');
        logEntry.style.cssText = 'padding: 0.5rem; border-bottom: 1px solid var(--border-color);';
        logEntry.innerHTML = `<small style="color: var(--text-secondary);">${timestamp}</small> - ${message}`;

        logContainer.insertBefore(logEntry, logContainer.firstChild);

        // Keep only last 50 entries
        while (logContainer.children.length > 50) {
            logContainer.removeChild(logContainer.lastChild);
        }
    },

    showAddScheme() {
        alert('Add Scheme functionality coming soon!');
    },

    editScheme(schemeId) {
        alert(`Edit scheme ${schemeId} - Coming soon!`);
    }
};

// Initialize dashboard on page load
const isDashboardPage = window.location.pathname.includes('admin_dashboard.html') ||
    window.location.pathname === '/admin/dashboard' ||
    document.getElementById('total-users') !== null; // Check for unique element

if (isDashboardPage) {
    document.addEventListener('DOMContentLoaded', function () {
        AdminDashboard.init();
    });
}

console.log('🔐 Admin Panel JavaScript Loaded');
