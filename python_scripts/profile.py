"""
User Profile Management Script
Handles viewing and updating user profile information
"""
import sys
import json
from datetime import datetime
from db_config import DatabaseConfig
from register import calculate_age, hash_password

def get_user_profile(user_id):
    """
    Get user profile information
    Args:
        user_id: User ID
    Returns:
        JSON response with user profile data
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Get user profile
        query = """
        SELECT id, full_name, email, phone, dob, gender, address, age, 
               created_at, updated_at, last_notification_date
        FROM Users
        WHERE id = %s
        """
        cursor.execute(query, (user_id,))
        user = cursor.fetchone()
        
        if not user:
            print(json.dumps({'success': False, 'error': 'User not found'}))
            return
        
        # Get application statistics
        cursor.execute(
            "SELECT COUNT(*) as total FROM Applications WHERE user_id = %s",
            (user_id,)
        )
        total_applications = cursor.fetchone()['total']
        
        cursor.execute(
            "SELECT COUNT(*) as approved FROM Applications WHERE user_id = %s AND status = 'Approved'",
            (user_id,)
        )
        approved_applications = cursor.fetchone()['approved']
        
        cursor.execute(
            "SELECT COUNT(*) as pending FROM Applications WHERE user_id = %s AND status = 'Pending'",
            (user_id,)
        )
        pending_applications = cursor.fetchone()['pending']
        
        # Convert dates to strings
        user['dob'] = user['dob'].strftime('%Y-%m-%d') if user['dob'] else None
        user['created_at'] = user['created_at'].strftime('%Y-%m-%d %H:%M:%S') if user['created_at'] else None
        user['updated_at'] = user['updated_at'].strftime('%Y-%m-%d %H:%M:%S') if user['updated_at'] else None
        user['last_notification_date'] = user['last_notification_date'].strftime('%Y-%m-%d') if user['last_notification_date'] else None
        
        # Add statistics
        user['statistics'] = {
            'total_applications': total_applications,
            'approved_applications': approved_applications,
            'pending_applications': pending_applications
        }
        
        result = {
            'success': True,
            'user': user
        }
        print(json.dumps(result))
        return result
        
    except Exception as e:
        result = {'success': False, 'error': str(e)}
        print(json.dumps(result))
        return result
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def update_user_profile(user_id, **kwargs):
    """
    Update user profile information
    Args:
        user_id: User ID
        **kwargs: Fields to update (full_name, phone, address, password, dob)
    Returns:
        JSON response with success status
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor()
        
        # Build update query dynamically
        update_fields = []
        update_values = []
        
        if kwargs.get('full_name'):
            update_fields.append('full_name = %s')
            update_values.append(kwargs['full_name'])
        
        if kwargs.get('phone'):
            update_fields.append('phone = %s')
            update_values.append(kwargs['phone'])
        
        if kwargs.get('address'):
            update_fields.append('address = %s')
            update_values.append(kwargs['address'])
        
        if kwargs.get('password'):
            update_fields.append('password = %s')
            update_values.append(hash_password(kwargs['password']))
        
        if kwargs.get('dob'):
            # Update DOB and recalculate age
            new_age = calculate_age(kwargs['dob'])
            if new_age is None:
                return
            update_fields.append('dob = %s')
            update_fields.append('age = %s')
            update_values.append(kwargs['dob'])
            update_values.append(new_age)
        
        if not update_fields:
            print(json.dumps({'success': False, 'error': 'No fields to update'}))
            return
        
        # Add user_id to values
        update_values.append(user_id)
        
        # Execute update query
        query = f"UPDATE Users SET {', '.join(update_fields)} WHERE id = %s"
        cursor.execute(query, update_values)
        connection.commit()
        
        if cursor.rowcount == 0:
            print(json.dumps({'success': False, 'error': 'User not found'}))
            return
        
        result = {
            'success': True,
            'message': 'Profile updated successfully',
            'updated_fields': len(update_fields)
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
        action = sys.argv[1]
        
        if action == 'get':
            if len(sys.argv) != 3:
                print(json.dumps({
                    'success': False,
                    'error': 'Usage: python profile.py get <user_id>'
                }))
                sys.exit(1)
            get_user_profile(int(sys.argv[2]))
        
        elif action == 'update':
            print(json.dumps({
                'success': False,
                'error': 'Use JSON input for update action'
            }))
        
        else:
            print(json.dumps({'success': False, 'error': 'Invalid action. Use "get" or "update"'}))
    
    else:
        # Read from stdin (for web form submission)
        try:
            input_data = sys.stdin.read()
            data = json.loads(input_data)
            
            action = data.get('action')
            
            if action == 'get':
                get_user_profile(data.get('user_id'))
            elif action == 'update':
                user_id = data.pop('user_id', None)
                data.pop('action', None)
                if user_id:
                    update_user_profile(user_id, **data)
                else:
                    print(json.dumps({'success': False, 'error': 'user_id is required'}))
            else:
                print(json.dumps({'success': False, 'error': 'Invalid action'}))
                
        except json.JSONDecodeError:
            print(json.dumps({'success': False, 'error': 'Invalid JSON input'}))
