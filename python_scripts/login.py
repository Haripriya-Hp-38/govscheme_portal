"""
User Login Script for GovScheme Portal
Handles user authentication
"""
import sys
import json
import hashlib
from db_config import DatabaseConfig

def hash_password(password):
    """
    Hash password using SHA-256
    Args:
        password: Plain text password
    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()

def login_user(email, password):
    """
    Authenticate user credentials
    Args:
        email: User's email address
        password: User's password
    Returns:
        JSON response with success status and user data
    """
    connection = None
    cursor = None
    
    try:
        # Hash the password
        hashed_password = hash_password(password)
        
        # Get database connection
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Check if user exists with matching credentials
        query = """
        SELECT id, full_name, email, phone, dob, gender, address, age, created_at
        FROM Users
        WHERE email = %s AND password = %s
        """
        cursor.execute(query, (email, hashed_password))
        user = cursor.fetchone()
        
        if user:
            # Convert datetime objects to strings for JSON serialization
            user['created_at'] = user['created_at'].strftime('%Y-%m-%d %H:%M:%S') if user['created_at'] else None
            user['dob'] = user['dob'].strftime('%Y-%m-%d') if user['dob'] else None
            
            result = {
                'success': True,
                'message': 'Login successful',
                'user': user
            }
            print(json.dumps(result))
            return result
        else:
            result = {
                'success': False,
                'error': 'Invalid email or password'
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
        if len(sys.argv) != 3:
            print(json.dumps({
                'success': False,
                'error': 'Usage: python login.py <email> <password>'
            }))
            sys.exit(1)
        
        login_user(sys.argv[1], sys.argv[2])
    else:
        # Read from stdin (for web form submission)
        try:
            input_data = sys.stdin.read()
            data = json.loads(input_data)
            
            login_user(
                data.get('email'),
                data.get('password')
            )
        except json.JSONDecodeError:
            print(json.dumps({'success': False, 'error': 'Invalid JSON input'}))
