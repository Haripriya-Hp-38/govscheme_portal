"""
Admin Operations Script for GovScheme Portal
Handles administrative tasks and statistics
"""
import sys
import json
from db_config import DatabaseConfig

def get_admin_stats():
    """Get overall portal statistics"""
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return

        cursor = connection.cursor(dictionary=True)
        
        # Get total users
        cursor.execute("SELECT COUNT(*) as total FROM Users")
        total_users = cursor.fetchone()['total']
        
        # Get total schemes
        cursor.execute("SELECT COUNT(*) as total FROM Schemes")
        total_schemes = cursor.fetchone()['total']
        
        # Get total applications
        cursor.execute("SELECT COUNT(*) as total FROM Applications")
        total_applications = cursor.fetchone()['total']
        
        # Get pending applications
        cursor.execute("SELECT COUNT(*) as total FROM Applications WHERE status = 'Pending'")
        pending_applications = cursor.fetchone()['total']
        
        connection.close()
        
        result = {
            'success': True,
            'stats': {
                'total_users': total_users,
                'total_schemes': total_schemes,
                'total_applications': total_applications,
                'pending_applications': pending_applications
            }
        }
        print(json.dumps(result))
        return result
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result

def get_all_users():
    """Get list of all registered users"""
    try:
        connection = DatabaseConfig.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, full_name, email, phone, dob, gender, age, status, created_at FROM Users ORDER BY created_at DESC")
        users = cursor.fetchall()
        
        # Convert datetime objects to string
        for user in users:
            user['created_at'] = str(user['created_at'])
            user['dob'] = str(user['dob'])
            
        connection.close()
        result = {'success': True, 'users': users}
        print(json.dumps(result))
        return result
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result

def get_all_schemes():
    """Get list of schemes with application counts"""
    try:
        connection = DatabaseConfig.get_connection()
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT s.*, COUNT(a.id) as application_count 
            FROM Schemes s
            LEFT JOIN Applications a ON s.id = a.scheme_id
            GROUP BY s.id
            ORDER BY s.created_at DESC
        """
        cursor.execute(query)
        schemes = cursor.fetchall()
        
        for scheme in schemes:
            scheme['created_at'] = str(scheme['created_at'])
            if scheme['application_deadline']:
                scheme['application_deadline'] = str(scheme['application_deadline'])
                
        connection.close()
        result = {'success': True, 'schemes': schemes}
        print(json.dumps(result))
        return result
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result

def get_all_applications():
    """Get all applications with user and scheme details"""
    try:
        connection = DatabaseConfig.get_connection()
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT a.id, a.status, a.applied_on, u.full_name as user_name, u.email as user_email, s.name as scheme_name
            FROM Applications a
            JOIN Users u ON a.user_id = u.id
            JOIN Schemes s ON a.scheme_id = s.id
            ORDER BY a.applied_on DESC
        """
        cursor.execute(query)
        applications = cursor.fetchall()
        
        for app in applications:
            app['applied_on'] = str(app['applied_on'])
            
        connection.close()
        result = {'success': True, 'applications': applications}
        print(json.dumps(result))
        return result
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result

def update_application_status(application_id, status):
    """Update status of a specific application"""
    try:
        connection = DatabaseConfig.get_connection()
        cursor = connection.cursor()
        query = "UPDATE Applications SET status = %s WHERE id = %s"
        cursor.execute(query, (status, application_id))
        connection.commit()
        connection.close()
        result = {'success': True, 'message': 'Status updated successfully'}
        print(json.dumps(result))
        return result
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result

if __name__ == "__main__":
    if len(sys.argv) > 1:
        action = sys.argv[1]
        if action == "stats":
            get_admin_stats()
        elif action == "users":
            get_all_users()
        elif action == "schemes":
            get_all_schemes()
        elif action == "applications":
            get_all_applications()
        elif action == "update_status" and len(sys.argv) > 3:
            update_application_status(sys.argv[2], sys.argv[3])
