"""
Database Configuration for GovScheme Portal
"""
import mysql.connector
from mysql.connector import Error

class DatabaseConfig:
    """Database connection configuration"""
    
    # MySQL Database Configuration
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',          # Change to your MySQL username
        'password': 'Haripriya@38',          # Change to your MySQL password
        'database': 'govscheme_portal',
        'port': 3306
    }
    
    @staticmethod
    def get_connection():
        """
        Create and return database connection
        Returns:
            connection object if successful, None otherwise
        """
        try:
            connection = mysql.connector.connect(**DatabaseConfig.DB_CONFIG)
            if connection.is_connected():
                return connection
        except Error as e:
            import sys
            print(f"Error connecting to MySQL: {e}", file=sys.stderr)
            return None
    
    @staticmethod
    def close_connection(connection, cursor=None):
        """
        Close database connection and cursor
        Args:
            connection: MySQL connection object
            cursor: MySQL cursor object (optional)
        """
        try:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
        except Error as e:
            import sys
            print(f"Error closing connection: {e}", file=sys.stderr)
