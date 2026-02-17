import mysql.connector
from mysql.connector import Error
import sys

def test_connection(user, password):
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user=user,
            password=password,
            port=3306
        )
        if connection.is_connected():
            connection.close()
            return True, None
    except Error as e:
        return False, str(e)
    return False, "Unknown error"

def main():
    print("="*60)
    print("MySQL Connection Diagnostic Tool")
    print("="*60)
    
    passwords_to_try = ['', 'root', 'password', 'mysql']
    found = False
    
    for pwd in passwords_to_try:
        print(f"Trying user='root' with password='{pwd}'...")
        success, error = test_connection('root', pwd)
        if success:
            print(f"\n[SUCCESS] Connected to MySQL using password: '{pwd}'")
            print("\nUpdating your configuration file...")
            update_config(pwd)
            found = True
            break
        else:
            print(f"  FAILED: {error}")
            
    if not found:
        print("\n" + "!"*60)
        print("COULD NOT CONNECT TO MYSQL AUTOMATICALLY")
        print("!"*60)
        print("\nPlease check:")
        print("1. Is your MySQL Server (XAMPP/WAMP/MySQL Installer) RUNNING?")
        print("2. What is your MySQL root password?")
        print("3. Are you using a different port than 3306?")
    
    print("\n" + "="*60)

def update_config(password):
    config_path = 'python_scripts/db_config.py'
    try:
        with open(config_path, 'r') as f:
            lines = f.readlines()
            
        with open(config_path, 'w') as f:
            for line in lines:
                if "'password':" in line:
                    f.write(f"        'password': '{password}',          # Updated by diagnostic tool\n")
                else:
                    f.write(line)
        print("Successfully updated 'python_scripts/db_config.py'")
    except Exception as e:
        print(f"Error updating config file: {e}")

if __name__ == "__main__":
    main()
