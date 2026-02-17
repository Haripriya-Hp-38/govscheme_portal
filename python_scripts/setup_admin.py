"""
Admin Setup Script for GovScheme Portal
Use this script to create or update admin credentials.
Usage: python setup_admin.py <username> <password>
"""
import sys
import os
from werkzeug.security import generate_password_hash

# Add parent directory to path to import db_config
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db_config import DatabaseConfig

def setup_admin(username, password):
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print("Error: Could not connect to database.")
            return

        cursor = connection.cursor()
        
        # Hash the password
        hashed_password = generate_password_hash(password)
        
        # Check if admin already exists
        cursor.execute("SELECT id FROM Admins WHERE username = %s", (username,))
        admin = cursor.fetchone()
        
        if admin:
            # Update existing admin
            cursor.execute(
                "UPDATE Admins SET password = %s WHERE username = %s",
                (hashed_password, username)
            )
            print(f"Success: Password for admin '{username}' updated successfully.")
        else:
            # Create new admin
            cursor.execute(
                "INSERT INTO Admins (username, password) VALUES (%s, %s)",
                (username, hashed_password)
            )
            print(f"Success: Admin user '{username}' created successfully.")
            
        connection.commit()
        connection.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python setup_admin.py <username> <new_password>")
        print("Example: python setup_admin.py admin my_new_secure_password")
    else:
        setup_admin(sys.argv[1], sys.argv[2])
