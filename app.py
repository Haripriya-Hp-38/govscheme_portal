"""
GovScheme Portal - Flask Application Server
Connects HTML frontend with Python backend scripts

Run with: python app.py
Access at: http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sys
import os
import json
import io
from datetime import datetime
from werkzeug.security import check_password_hash

# Add python_scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python_scripts'))

# Import backend modules
from db_config import DatabaseConfig
import register as register_module
import login as login_module
import apply_scheme as apply_module
import track_status as track_module
import profile as profile_module
import fetch_schemes_api as api_module
import update_age_notifications as age_module
import admin_ops as admin_module

app = Flask(__name__, 
            static_folder='.',
            static_url_path='')
app.secret_key = 'govscheme_portal_secret_key_change_in_production'  # Change this in production!

# Enable CORS for development
CORS(app)

# ================================
# ROUTES - HTML Pages
# ================================

@app.route('/')
def index():
    """Homepage"""
    return app.send_static_file('index.html')

@app.route('/register.html')
def register_page():
    """Registration page"""
    return app.send_static_file('register.html')

@app.route('/login.html')
def login_page():
    """Login page"""
    return app.send_static_file('login.html')

@app.route('/apply_scheme.html')
def apply_scheme_page():
    """Apply for schemes page"""
    return app.send_static_file('apply_scheme.html')

@app.route('/track_status.html')
def track_status_page():
    """Track application status page"""
    return app.send_static_file('track_status.html')

@app.route('/profile.html')
def profile_page():
    """User profile page"""
    return app.send_static_file('profile.html')

@app.route('/admin')
def admin_redirect():
    """Redirect to admin login"""
    return redirect(url_for('admin_login'))

@app.route('/admin/login')
def admin_login():
    """Admin login page"""
    return app.send_static_file('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard page"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return app.send_static_file('admin_dashboard.html')

# ================================
# API ROUTES - Backend Operations
# ================================


@app.route('/api/register', methods=['POST'])
def api_register():
    """User registration API"""
    try:
        data = request.get_json()
        
        # Use return value directly from backend module
        result = register_module.register_user(
            data.get('full_name'),
            data.get('email'),
            data.get('password'),
            data.get('phone'),
            data.get('dob'),
            data.get('gender'),
            data.get('address')
        )
        
        # Fallback if result is None
        if result is None:
            result = {'success': False, 'error': 'Registration failed (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    """User login API"""
    try:
        data = request.get_json()
        
        # Use return value directly from backend module
        result = login_module.login_user(
            data.get('email'),
            data.get('password')
        )
        
        # Fallback if result is None
        if result is None:
            result = {'success': False, 'error': 'Login failed (no response)'}
        
        # Set session if login successful
        if result.get('success'):
            session['user_id'] = result['user']['id']
            session['user_email'] = result['user']['email']
            session['user_name'] = result['user']['full_name']
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """User logout API"""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/schemes/list', methods=['POST'])
def api_schemes_list():
    """List available schemes for user"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # Use return value
        result = apply_module.get_available_schemes(user_id)
        
        if result is None:
            result = {'success': False, 'error': 'Failed to load schemes (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/schemes/apply', methods=['POST'])
def api_schemes_apply():
    """Apply for a scheme"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        scheme_id = data.get('scheme_id')
        
        # Use return value
        result = apply_module.apply_for_scheme(user_id, scheme_id)
        
        if result is None:
            result = {'success': False, 'error': 'Application failed (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/applications/list', methods=['POST'])
def api_applications_list():
    """List user's applications"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # Use return value
        result = track_module.track_applications(user_id)
        
        if result is None:
            result = {'success': False, 'error': 'Failed to list applications (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/applications/details', methods=['POST'])
def api_applications_details():
    """Get application details"""
    try:
        data = request.get_json()
        application_id = data.get('application_id')
        user_id = data.get('user_id')
        
        # Use return value
        result = track_module.get_application_details(application_id, user_id)
        
        if result is None:
            result = {'success': False, 'error': 'Failed to get details (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/profile/get', methods=['POST'])
def api_profile_get():
    """Get user profile"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # Use return value
        result = profile_module.get_user_profile(user_id)
        
        if result is None:
            result = {'success': False, 'error': 'Failed to get profile (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/profile/update', methods=['POST'])
def api_profile_update():
    """Update user profile"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # Remove action and user_id from data
        update_data = {k: v for k, v in data.items() if k not in ['action', 'user_id']}
        
        # Use return value
        result = profile_module.update_user_profile(user_id, **update_data)
        
        if result is None:
            result = {'success': False, 'error': 'Update failed (no response)'}
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ================================
# ADMIN API ROUTES
# ================================

@app.route('/api/admin/login', methods=['POST'])
def api_admin_login():
    """Admin login API"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Connect to database to check admin credentials
        connection = DatabaseConfig.get_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
            
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Admins WHERE username = %s", (username,))
        admin = cursor.fetchone()
        
        if admin and check_password_hash(admin['password'], password):
            # Update last login
            cursor.execute("UPDATE Admins SET last_login = %s WHERE id = %s", (datetime.now(), admin['id']))
            connection.commit()
            connection.close()
            
            session['admin_logged_in'] = True
            session['admin_username'] = admin['username']
            return jsonify({'success': True, 'admin': {'username': admin['username']}})
        else:
            # Fallback for initial setup if no admin exists yet
            cursor.execute("SELECT COUNT(*) as count FROM Admins")
            count = cursor.fetchone()['count']
            connection.close()
            
            if count == 0 and username == "admin" and password == "admin123":
                session['admin_logged_in'] = True
                return jsonify({'success': True, 'admin': {'username': 'admin'}, 'warning': 'Using default credentials. Please run setup_admin.py to secure your account.'})
                
            return jsonify({'success': False, 'error': 'Invalid admin credentials'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/logout', methods=['POST'])
def api_admin_logout():
    """Admin logout API"""
    session.pop('admin_logged_in', None)
    return jsonify({'success': True})

@app.route('/api/admin/stats', methods=['POST'])
def api_admin_stats():
    """Get portal statistics"""
    result = admin_module.get_admin_stats()
    return jsonify(result)

@app.route('/api/admin/users', methods=['POST'])
def api_admin_users():
    """Get all users"""
    result = admin_module.get_all_users()
    return jsonify(result)

@app.route('/api/admin/schemes', methods=['POST'])
def api_admin_schemes():
    """Get all schemes with counts"""
    result = admin_module.get_all_schemes()
    return jsonify(result)

@app.route('/api/admin/applications', methods=['POST'])
def api_admin_applications():
    """Get all applications"""
    result = admin_module.get_all_applications()
    return jsonify(result)

@app.route('/api/admin/applications/update-status', methods=['POST'])
def api_admin_update_status():
    """Update application status"""
    data = request.get_json()
    app_id = data.get('application_id')
    status = data.get('status')
    
    result = admin_module.update_application_status(app_id, status)
    return jsonify(result)

@app.route('/api/admin/fetch-schemes', methods=['POST'])
def api_admin_fetch_schemes():
    """Fetch schemes from external API (Admin only)"""
    try:
        data = request.get_json()
        api_type = data.get('api_type', 'mock')
        api_key = data.get('api_key')
        
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        api_module.fetch_and_update_schemes(api_type, api_key)
        
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        result = json.loads(output)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/update-ages', methods=['POST'])
def api_admin_update_ages():
    """Update user ages (Admin only)"""
    try:
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        updated_users = age_module.update_user_ages()
        
        sys.stdout = old_stdout
        
        return jsonify({
            'success': True,
            'updated_count': len(updated_users),
            'users': updated_users
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/send-notifications', methods=['POST'])
def api_admin_send_notifications():
    """Send WhatsApp notifications (Admin only)"""
    try:
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        age_module.check_and_notify_users()
        
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        result = json.loads(output)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ================================
# ERROR HANDLERS
# ================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'success': False, 'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# ================================
# DATABASE TEST ROUTE
# ================================

@app.route('/api/test/database', methods=['GET'])
def test_database():
    """Test database connection"""
    try:
        connection = DatabaseConfig.get_connection()
        if connection:
            cursor = connection.cursor(dictionary=True)
            
            # Get counts
            cursor.execute("SELECT COUNT(*) as count FROM Users")
            users = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM Schemes")
            schemes = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM Applications")
            applications = cursor.fetchone()['count']
            
            connection.close()
            
            return jsonify({
                'success': True,
                'database': 'Connected',
                'users': users,
                'schemes': schemes,
                'applications': applications
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Database connection failed'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ================================
# MAIN APPLICATION
# ================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("GovScheme Portal - Flask Application Server")
    print("="*60)
    print("\nServer starting...")
    print("Access the application at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api/*")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*60 + "\n")
    
    # Run the Flask application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True  # Set to False in production
    )
