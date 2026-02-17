import mysql.connector
from mysql.connector import Error
import sys
import os

# Add python_scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python_scripts'))
from db_config import DatabaseConfig

def setup_database():
    print("="*60)
    print("GovScheme Portal - Database Setup Script")
    print("="*60)
    
    config = DatabaseConfig.DB_CONFIG.copy()
    db_name = config.pop('database')
    
    connection = None
    try:
        # Connect to MySQL server
        print(f"Connecting to MySQL server at {config['host']}...")
        connection = mysql.connector.connect(**config)
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create Database
            print(f"Creating database '{db_name}' if it doesn't exist...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            cursor.execute(f"USE {db_name}")
            
            # Read and execute SQL file
            sql_file_path = os.path.join(os.path.dirname(__file__), 'database.sql')
            if os.path.exists(sql_file_path):
                print(f"Executing {sql_file_path}...")
                with open(sql_file_path, 'r') as f:
                    sql_commands = f.read().split(';')
                    
                    for command in sql_commands:
                        if command.strip():
                            try:
                                cursor.execute(command)
                            except Error as e:
                                # Ignore "Database already exists" errors in the SQL file
                                if "database exists" not in str(e).lower():
                                    print(f"Warning/Error during execution: {e}")
                
                print("\nDONE: Database and tables created successfully!")
            else:
                print(f"ERROR: {sql_file_path} not found!")
                
            connection.commit()
            
    except Error as e:
        print(f"ERROR connecting to MySQL: {e}")
        print("\nPlease ensure:")
        print("1. MySQL server (XAMPP/WAMP/MySQL Installer) is running")
        print("2. Your username and password in 'python_scripts/db_config.py' are correct")
    finally:
        if connection and connection.is_connected():
            connection.close()
            print("\nDatabase connection closed.")
    print("="*60)

if __name__ == "__main__":
    setup_database()
