"""
Age Update and WhatsApp Notification Script
Updates user ages automatically and sends WhatsApp notifications for eligible schemes
"""
import sys
import json
from datetime import datetime, date
from db_config import DatabaseConfig

# Twilio Configuration
# Sign up at https://www.twilio.com/ to get these credentials
TWILIO_CONFIG = {
    'account_sid': 'YOUR_TWILIO_ACCOUNT_SID',
    'auth_token': 'YOUR_TWILIO_AUTH_TOKEN',
    'whatsapp_from': 'whatsapp:+14155238886',  # Twilio sandbox number
    'enabled': False  # Set to True after configuring Twilio
}

# Alternative: WhatsApp Cloud API Configuration
# Sign up at https://developers.facebook.com/docs/whatsapp/cloud-api
WHATSAPP_CLOUD_CONFIG = {
    'access_token': 'YOUR_WHATSAPP_CLOUD_API_TOKEN',
    'phone_number_id': 'YOUR_PHONE_NUMBER_ID',
    'enabled': False  # Set to True after configuring WhatsApp Cloud API
}

def calculate_age(dob):
    """
    Calculate age from date of birth
    Args:
        dob: Date of birth (date object)
    Returns:
        Age in years
    """
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age

def update_user_ages():
    """
    Update ages for all users based on their date of birth
    Returns:
        List of users whose age was updated
    """
    connection = None
    cursor = None
    updated_users = []
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            return []
        
        cursor = connection.cursor(dictionary=True)
        
        # Get all users
        cursor.execute("SELECT id, full_name, email, phone, dob, age FROM Users")
        users = cursor.fetchall()
        
        for user in users:
            new_age = calculate_age(user['dob'])
            
            # Update if age has changed
            if new_age != user['age']:
                cursor.execute(
                    "UPDATE Users SET age = %s WHERE id = %s",
                    (new_age, user['id'])
                )
                user['old_age'] = user['age']
                user['new_age'] = new_age
                updated_users.append(user)
        
        connection.commit()
        
    except Exception as e:
        print(f"Error updating ages: {e}")
        if connection:
            connection.rollback()
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)
    
    return updated_users

def get_eligible_schemes_for_user(user_id, user_age):
    """
    Get schemes that user is eligible for but hasn't applied to
    """
    connection = None
    cursor = None
    schemes = []
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            return []
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT s.id, s.name, s.description, s.category, s.min_age, s.max_age
        FROM Schemes s
        LEFT JOIN Applications a ON s.id = a.scheme_id AND a.user_id = %s
        WHERE s.min_age <= %s AND s.max_age >= %s
        AND a.id IS NULL
        """
        cursor.execute(query, (user_id, user_age, user_age))
        schemes = cursor.fetchall()
        
    except Exception as e:
        print(f"Error fetching schemes: {e}")
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)
    
    return schemes

def send_whatsapp_notification_twilio(phone_number, message):
    """
    Send WhatsApp notification using Twilio API
    Args:
        phone_number: Recipient's phone number (format: +91XXXXXXXXXX)
        message: Message to send
    Returns:
        Success status
    """
    if not TWILIO_CONFIG['enabled']:
        print(f"[SIMULATION] WhatsApp to {phone_number}: {message}")
        return True
    
    try:
        from twilio.rest import Client
        
        client = Client(
            TWILIO_CONFIG['account_sid'],
            TWILIO_CONFIG['auth_token']
        )
        
        # Ensure phone number is in correct format
        if not phone_number.startswith('+'):
            phone_number = '+91' + phone_number.lstrip('0')
        
        message = client.messages.create(
            body=message,
            from_=TWILIO_CONFIG['whatsapp_from'],
            to=f'whatsapp:{phone_number}'
        )
        
        return True
        
    except Exception as e:
        print(f"Error sending WhatsApp via Twilio: {e}")
        return False

def send_whatsapp_notification_cloud(phone_number, message):
    """
    Send WhatsApp notification using WhatsApp Cloud API
    Args:
        phone_number: Recipient's phone number
        message: Message to send
    Returns:
        Success status
    """
    if not WHATSAPP_CLOUD_CONFIG['enabled']:
        print(f"[SIMULATION] WhatsApp to {phone_number}: {message}")
        return True
    
    try:
        import requests
        
        url = f"https://graph.facebook.com/v18.0/{WHATSAPP_CLOUD_CONFIG['phone_number_id']}/messages"
        
        headers = {
            'Authorization': f"Bearer {WHATSAPP_CLOUD_CONFIG['access_token']}",
            'Content-Type': 'application/json'
        }
        
        # Ensure phone number is in correct format (remove + and spaces)
        phone_number = phone_number.replace('+', '').replace(' ', '')
        if not phone_number.startswith('91'):
            phone_number = '91' + phone_number.lstrip('0')
        
        payload = {
            'messaging_product': 'whatsapp',
            'to': phone_number,
            'type': 'text',
            'text': {
                'body': message
            }
        }
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        return True
        
    except Exception as e:
        print(f"Error sending WhatsApp via Cloud API: {e}")
        return False

def send_whatsapp_notification(phone_number, message, method='twilio'):
    """
    Send WhatsApp notification using specified method
    """
    if method == 'twilio':
        return send_whatsapp_notification_twilio(phone_number, message)
    elif method == 'cloud':
        return send_whatsapp_notification_cloud(phone_number, message)
    else:
        print(f"Invalid notification method: {method}")
        return False

def check_and_notify_users():
    """
    Check for users who need to be notified about eligible schemes
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            return
        
        cursor = connection.cursor(dictionary=True)
        
        # Get users who haven't been notified today
        today = date.today()
        
        query = """
        SELECT id, full_name, email, phone, age, last_notification_date
        FROM Users
        WHERE last_notification_date IS NULL OR last_notification_date < %s
        """
        cursor.execute(query, (today,))
        users = cursor.fetchall()
        
        notification_count = 0
        
        for user in users:
            # Get eligible schemes for this user
            schemes = get_eligible_schemes_for_user(user['id'], user['age'])
            
            if schemes:
                # Create notification message
                scheme_names = ', '.join([s['name'] for s in schemes[:3]])
                if len(schemes) > 3:
                    scheme_names += f" and {len(schemes) - 3} more"
                
                message = f"""
Hello {user['full_name']},

Good news! You are now eligible for the following government schemes:

{scheme_names}

Visit GovScheme Portal to apply now!

This is an automated message from GovScheme Portal.
                """.strip()
                
                # Send WhatsApp notification
                if send_whatsapp_notification(user['phone'], message):
                    # Update last notification date
                    cursor.execute(
                        "UPDATE Users SET last_notification_date = %s WHERE id = %s",
                        (today, user['id'])
                    )
                    notification_count += 1
        
        connection.commit()
        
        print(json.dumps({
            'success': True,
            'message': f'{notification_count} notifications sent',
            'users_checked': len(users)
        }))
        
    except Exception as e:
        print(json.dumps({'success': False, 'error': str(e)}))
        if connection:
            connection.rollback()
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def run_age_update_and_notify():
    """
    Main function to update ages and send notifications
    """
    print("=" * 50)
    print("Starting Age Update and Notification Process")
    print("=" * 50)
    
    # Step 1: Update user ages
    print("\n1. Updating user ages...")
    updated_users = update_user_ages()
    print(f"   ✓ Updated ages for {len(updated_users)} users")
    
    if updated_users:
        for user in updated_users:
            print(f"   - {user['full_name']}: {user['old_age']} → {user['new_age']} years")
    
    # Step 2: Check and notify users about eligible schemes
    print("\n2. Checking eligible schemes and sending notifications...")
    check_and_notify_users()
    
    print("\n" + "=" * 50)
    print("Process Completed")
    print("=" * 50)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        action = sys.argv[1]
        
        if action == 'update_ages':
            updated_users = update_user_ages()
            print(json.dumps({
                'success': True,
                'updated_count': len(updated_users),
                'users': updated_users
            }, default=str))
        
        elif action == 'notify':
            check_and_notify_users()
        
        elif action == 'full':
            run_age_update_and_notify()
        
        else:
            print(json.dumps({
                'success': False,
                'error': 'Invalid action. Use: update_ages, notify, or full'
            }))
    else:
        # Default: Run full process
        run_age_update_and_notify()
