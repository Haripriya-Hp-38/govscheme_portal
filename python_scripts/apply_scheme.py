"""
Apply for Scheme Script for GovScheme Portal
Handles scheme application submission
"""
import sys
import json
from db_config import DatabaseConfig

def check_eligibility(user_id, scheme_id):
    """
    Check if user is eligible for the scheme based on age
    Args:
        user_id: User ID
        scheme_id: Scheme ID
    Returns:
        Tuple (is_eligible, message)
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            return False, "Database connection failed"
        
        cursor = connection.cursor(dictionary=True)
        
        # Get user's age
        cursor.execute("SELECT age FROM Users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return False, "User not found"
        
        # Get scheme's age requirements
        cursor.execute("SELECT min_age, max_age, name FROM Schemes WHERE id = %s", (scheme_id,))
        scheme = cursor.fetchone()
        
        if not scheme:
            return False, "Scheme not found"
        
        user_age = user['age']
        min_age = scheme['min_age']
        max_age = scheme['max_age']
        
        if user_age < min_age or user_age > max_age:
            return False, f"Age requirement not met. Required age: {min_age}-{max_age}, Your age: {user_age}"
        
        return True, "Eligible"
    
    except Exception as e:
        return False, str(e)
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def apply_for_scheme(user_id, scheme_id):
    """
    Apply for a government scheme
    Args:
        user_id: User ID applying for the scheme
        scheme_id: Scheme ID to apply for
    Returns:
        JSON response with success status
    """
    connection = None
    cursor = None
    
    try:
        # Check eligibility first
        is_eligible, message = check_eligibility(user_id, scheme_id)
        
        if not is_eligible:
            result = {
                'success': False,
                'error': message
            }
            print(json.dumps(result))
            return result
        
        # Get database connection
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor()
        
        # Check if user has already applied for this scheme
        cursor.execute(
            "SELECT id FROM Applications WHERE user_id = %s AND scheme_id = %s",
            (user_id, scheme_id)
        )
        existing_application = cursor.fetchone()
        
        if existing_application:
            print(json.dumps({
                'success': False,
                'error': 'You have already applied for this scheme'
            }))
            return
        
        # Insert new application
        query = """
        INSERT INTO Applications (user_id, scheme_id, status)
        VALUES (%s, %s, 'Pending')
        """
        cursor.execute(query, (user_id, scheme_id))
        connection.commit()
        
        application_id = cursor.lastrowid
        
        result = {
            'success': True,
            'message': 'Application submitted successfully',
            'application_id': application_id,
            'status': 'Pending'
        }
        print(json.dumps(result))
        return result
        
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result
        if connection:
            connection.rollback()
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def get_available_schemes(user_id):
    """
    Get all schemes available for a user based on eligibility
    Args:
        user_id: User ID
    Returns:
        JSON response with available schemes
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Get user's age
        cursor.execute("SELECT age FROM Users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            print(json.dumps({'success': False, 'error': 'User not found'}))
            return
        
        user_age = user['age']
        
        # Get all schemes the user is eligible for and hasn't applied to
        query = """
        SELECT s.id, s.name, s.description, s.category, s.eligibility, 
               s.min_age, s.max_age, s.application_deadline,
               CASE WHEN a.id IS NOT NULL THEN 1 ELSE 0 END as already_applied
        FROM Schemes s
        LEFT JOIN Applications a ON s.id = a.scheme_id AND a.user_id = %s
        WHERE s.min_age <= %s AND s.max_age >= %s
        ORDER BY already_applied, s.category, s.name
        """
        cursor.execute(query, (user_id, user_age, user_age))
        schemes = cursor.fetchall()
        
        # Convert dates to strings for JSON serialization
        for scheme in schemes:
            if scheme['application_deadline']:
                scheme['application_deadline'] = scheme['application_deadline'].strftime('%Y-%m-%d')
        
        result = {
            'success': True,
            'schemes': schemes,
            'user_age': user_age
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
        
        if action == 'apply':
            if len(sys.argv) != 4:
                print(json.dumps({
                    'success': False,
                    'error': 'Usage: python apply_scheme.py apply <user_id> <scheme_id>'
                }))
                sys.exit(1)
            apply_for_scheme(int(sys.argv[2]), int(sys.argv[3]))
        
        elif action == 'list':
            if len(sys.argv) != 3:
                print(json.dumps({
                    'success': False,
                    'error': 'Usage: python apply_scheme.py list <user_id>'
                }))
                sys.exit(1)
            get_available_schemes(int(sys.argv[2]))
        
        else:
            print(json.dumps({'success': False, 'error': 'Invalid action. Use "apply" or "list"'}))
    
    else:
        # Read from stdin (for web form submission)
        try:
            input_data = sys.stdin.read()
            data = json.loads(input_data)
            
            action = data.get('action')
            
            if action == 'apply':
                apply_for_scheme(
                    data.get('user_id'),
                    data.get('scheme_id')
                )
            elif action == 'list':
                get_available_schemes(data.get('user_id'))
            else:
                print(json.dumps({'success': False, 'error': 'Invalid action'}))
                
        except json.JSONDecodeError:
            print(json.dumps({'success': False, 'error': 'Invalid JSON input'}))
