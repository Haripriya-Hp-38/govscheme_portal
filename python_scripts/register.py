"""
User Registration Script for GovScheme Portal
Handles user registration and stores data in MySQL database
"""
import sys
import json
import hashlib
from datetime import datetime, date
from db_config import DatabaseConfig

def calculate_age(dob):
    """
    Calculate age from date of birth
    Args:
        dob: Date of birth in YYYY-MM-DD format
    Returns:
        Age in years
    """
    try:
        birth_date = datetime.strptime(dob, '%Y-%m-%d').date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    except Exception as e:
        print(json.dumps({'success': False, 'error': f'Invalid date format: {str(e)}'}))
        return None

def hash_password(password):
    """
    Hash password using SHA-256
    Args:
        password: Plain text password
    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(full_name, email, password, phone, dob, gender, address):
    """
    Register a new user in the database
    Args:
        full_name: User's full name
        email: User's email address
        password: User's password (will be hashed)
        phone: User's phone number
        dob: Date of birth (YYYY-MM-DD)
        gender: User's gender
        address: User's address
    Returns:
        JSON response with success status
    """
    connection = None
    cursor = None
    
    try:
        # Calculate age from DOB
        age = calculate_age(dob)
        if age is None:
            return
        
        # Hash the password
        hashed_password = hash_password(password)
        
        # Get database connection
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor()
        
        # Check if email already exists
        cursor.execute("SELECT id FROM Users WHERE email = %s", (email,))
        if cursor.fetchone():
            print(json.dumps({'success': False, 'error': 'Email already registered'}))
            return
        
        # Insert new user
        query = """
        INSERT INTO Users (full_name, email, password, phone, dob, gender, address, age)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (full_name, email, hashed_password, phone, dob, gender, address, age)
        
        cursor.execute(query, values)
        connection.commit()
        
        user_id = cursor.lastrowid
        result = {
            'success': True,
            'message': 'Registration successful',
            'user_id': user_id,
            'age': age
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

if __name__ == "__main__":
    # Read input from command line arguments or stdin
    if len(sys.argv) > 1:
        # Command line mode
        if len(sys.argv) != 8:
            print(json.dumps({
                'success': False,
                'error': 'Usage: python register.py <full_name> <email> <password> <phone> <dob> <gender> <address>'
            }))
            sys.exit(1)
        
        register_user(
            sys.argv[1],  # full_name
            sys.argv[2],  # email
            sys.argv[3],  # password
            sys.argv[4],  # phone
            sys.argv[5],  # dob
            sys.argv[6],  # gender
            sys.argv[7]   # address
        )
    else:
        # Read from stdin (for web form submission)
        try:
            input_data = sys.stdin.read()
            data = json.loads(input_data)
            
            register_user(
                data.get('full_name'),
                data.get('email'),
                data.get('password'),
                data.get('phone'),
                data.get('dob'),
                data.get('gender'),
                data.get('address')
            )
        except json.JSONDecodeError:
            print(json.dumps({'success': False, 'error': 'Invalid JSON input'}))
