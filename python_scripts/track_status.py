"""
Track Application Status Script for GovScheme Portal
Allows users to view their application status
"""
import sys
import json
from db_config import DatabaseConfig

def track_applications(user_id):
    """
    Get all applications for a user
    Args:
        user_id: User ID
    Returns:
        JSON response with all applications and their status
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Get all applications with scheme details
        query = """
        SELECT 
            a.id as application_id,
            a.status,
            a.applied_on,
            a.updated_at,
            s.id as scheme_id,
            s.name as scheme_name,
            s.description as scheme_description,
            s.category
        FROM Applications a
        INNER JOIN Schemes s ON a.scheme_id = s.id
        WHERE a.user_id = %s
        ORDER BY a.applied_on DESC
        """
        cursor.execute(query, (user_id,))
        applications = cursor.fetchall()
        
        # Convert datetime objects to strings for JSON serialization
        for app in applications:
            app['applied_on'] = app['applied_on'].strftime('%Y-%m-%d %H:%M:%S') if app['applied_on'] else None
            app['updated_at'] = app['updated_at'].strftime('%Y-%m-%d %H:%M:%S') if app['updated_at'] else None
        
        result = {
            'success': True,
            'applications': applications,
            'total_applications': len(applications)
        }
        print(json.dumps(result))
        return result
        
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def get_application_details(application_id, user_id):
    """
    Get detailed information about a specific application
    Args:
        application_id: Application ID
        user_id: User ID (for verification)
    Returns:
        JSON response with application details
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Get application details
        query = """
        SELECT 
            a.id as application_id,
            a.status,
            a.applied_on,
            a.updated_at,
            s.id as scheme_id,
            s.name as scheme_name,
            s.description as scheme_description,
            s.category,
            s.eligibility,
            s.min_age,
            s.max_age,
            s.application_deadline,
            u.full_name,
            u.email,
            u.phone,
            u.age
        FROM Applications a
        INNER JOIN Schemes s ON a.scheme_id = s.id
        INNER JOIN Users u ON a.user_id = u.id
        WHERE a.id = %s AND a.user_id = %s
        """
        cursor.execute(query, (application_id, user_id))
        application = cursor.fetchone()
        
        if not application:
            result = {
                'success': False,
                'error': 'Application not found or access denied'
            }
            print(json.dumps(result))
            return result
        
        # Convert datetime/date objects to strings for JSON serialization
        application['applied_on'] = application['applied_on'].strftime('%Y-%m-%d %H:%M:%S') if application['applied_on'] else None
        application['updated_at'] = application['updated_at'].strftime('%Y-%m-%d %H:%M:%S') if application['updated_at'] else None
        application['application_deadline'] = application['application_deadline'].strftime('%Y-%m-%d') if application['application_deadline'] else None
        
        result = {
            'success': True,
            'application': application
        }
        print(json.dumps(result))
        return result
        
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

if __name__ == "__main__":
    # Read input from command line arguments or stdin
    if len(sys.argv) > 1:
        # Command line mode
        action = sys.argv[1]
        
        if action == 'list':
            if len(sys.argv) != 3:
                print(json.dumps({
                    'success': False,
                    'error': 'Usage: python track_status.py list <user_id>'
                }))
                sys.exit(1)
            track_applications(int(sys.argv[2]))
        
        elif action == 'details':
            if len(sys.argv) != 4:
                print(json.dumps({
                    'success': False,
                    'error': 'Usage: python track_status.py details <application_id> <user_id>'
                }))
                sys.exit(1)
            get_application_details(int(sys.argv[2]), int(sys.argv[3]))
        
        else:
            print(json.dumps({'success': False, 'error': 'Invalid action. Use "list" or "details"'}))
    
    else:
        # Read from stdin (for web form submission)
        try:
            input_data = sys.stdin.read()
            data = json.loads(input_data)
            
            action = data.get('action')
            
            if action == 'list':
                track_applications(data.get('user_id'))
            elif action == 'details':
                get_application_details(
                    data.get('application_id'),
                    data.get('user_id')
                )
            else:
                print(json.dumps({'success': False, 'error': 'Invalid action'}))
                
        except json.JSONDecodeError:
            print(json.dumps({'success': False, 'error': 'Invalid JSON input'}))
