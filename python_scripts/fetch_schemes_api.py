"""
Fetch Government Schemes from API
This script fetches schemes from a government API and updates the database
"""
import sys
import json
import requests
from db_config import DatabaseConfig

# API Configuration
# Note: Replace with actual government schemes API endpoint
# Example APIs:
# - India Gov API: https://api.data.gov.in/
# - Mock API for testing: https://jsonplaceholder.typicode.com/posts

API_ENDPOINTS = {
    # Using mock data for demonstration
    # Replace with actual government schemes API
    'mock': 'https://jsonplaceholder.typicode.com/posts',
    
    # Example: India's Open Government Data Platform
    # You need to register and get an API key from https://data.gov.in/
    'india_gov': 'https://api.data.gov.in/resource/RESOURCE_ID',
    
    # Custom mock server (you can create your own)
    'custom': 'http://localhost:5000/api/schemes'
}

def fetch_schemes_from_api(api_type='mock', api_key=None):
    """
    Fetch schemes data from external API
    Args:
        api_type: Type of API to use (mock, india_gov, custom)
        api_key: API key if required
    Returns:
        List of schemes or None
    """
    try:
        url = API_ENDPOINTS.get(api_type)
        
        if not url:
            print(json.dumps({'success': False, 'error': f'Invalid API type: {api_type}'}))
            return None
        
        headers = {}
        params = {}
        
        # Add API key if provided
        if api_key:
            params['api-key'] = api_key
        
        # Make API request
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Transform data based on API type
        if api_type == 'mock':
            # Transform mock data to scheme format
            schemes = transform_mock_data(data)
        elif api_type == 'india_gov':
            # Transform India Gov API data
            schemes = transform_india_gov_data(data)
        else:
            schemes = data
        
        return schemes
        
    except requests.RequestException as e:
        print(json.dumps({'success': False, 'error': f'API request failed: {str(e)}'}))
        return None
    except Exception as e:
        print(json.dumps({'success': False, 'error': str(e)}))
        return None

def transform_mock_data(data):
    """
    Transform mock API data to scheme format
    This is for demonstration purposes
    """
    schemes = []
    
    # Take first 5 items from mock data
    for item in data[:5]:
        scheme = {
            'name': item.get('title', 'Unknown Scheme'),
            'description': item.get('body', 'No description available'),
            'category': 'General',
            'eligibility': 'All Indian citizens',
            'min_age': 18,
            'max_age': 60,
            'application_deadline': None,
            'api_source': 'mock_api'
        }
        schemes.append(scheme)
    
    return schemes

def transform_india_gov_data(data):
    """
    Transform India Government API data to scheme format
    Adjust this based on actual API response structure
    """
    schemes = []
    
    # Adjust field mapping based on actual API structure
    records = data.get('records', [])
    
    for record in records:
        scheme = {
            'name': record.get('scheme_name', 'Unknown Scheme'),
            'description': record.get('description', 'No description available'),
            'category': record.get('category', 'General'),
            'eligibility': record.get('eligibility_criteria', 'See official documentation'),
            'min_age': record.get('min_age', 0),
            'max_age': record.get('max_age', 150),
            'application_deadline': record.get('deadline', None),
            'api_source': 'india_gov_api'
        }
        schemes.append(scheme)
    
    return schemes

def update_schemes_in_database(schemes):
    """
    Update schemes in the database
    Adds new schemes and updates existing ones
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print(json.dumps({'success': False, 'error': 'Database connection failed'}))
            return
        
        cursor = connection.cursor()
        
        added_count = 0
        updated_count = 0
        
        for scheme in schemes:
            # Check if scheme already exists (by name)
            cursor.execute("SELECT id FROM Schemes WHERE name = %s", (scheme['name'],))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing scheme
                query = """
                UPDATE Schemes 
                SET description = %s, category = %s, eligibility = %s,
                    min_age = %s, max_age = %s, application_deadline = %s,
                    api_source = %s
                WHERE name = %s
                """
                values = (
                    scheme['description'],
                    scheme['category'],
                    scheme['eligibility'],
                    scheme['min_age'],
                    scheme['max_age'],
                    scheme['application_deadline'],
                    scheme['api_source'],
                    scheme['name']
                )
                cursor.execute(query, values)
                updated_count += 1
            else:
                # Insert new scheme
                query = """
                INSERT INTO Schemes (name, description, category, eligibility, 
                                   min_age, max_age, application_deadline, api_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                values = (
                    scheme['name'],
                    scheme['description'],
                    scheme['category'],
                    scheme['eligibility'],
                    scheme['min_age'],
                    scheme['max_age'],
                    scheme['application_deadline'],
                    scheme['api_source']
                )
                cursor.execute(query, values)
                added_count += 1
        
        connection.commit()
        
        print(json.dumps({
            'success': True,
            'message': 'Schemes updated successfully',
            'added': added_count,
            'updated': updated_count,
            'total': len(schemes)
        }))
        
    except Exception as e:
        print(json.dumps({'success': False, 'error': str(e)}))
        if connection:
            connection.rollback()
    
    finally:
        DatabaseConfig.close_connection(connection, cursor)

def fetch_and_update_schemes(api_type='mock', api_key=None):
    """
    Main function to fetch schemes from API and update database
    """
    # Fetch schemes from API
    schemes = fetch_schemes_from_api(api_type, api_key)
    
    if not schemes:
        return
    
    # Update database
    update_schemes_in_database(schemes)

if __name__ == "__main__":
    # Read input from command line arguments
    if len(sys.argv) > 1:
        api_type = sys.argv[1]
        api_key = sys.argv[2] if len(sys.argv) > 2 else None
        fetch_and_update_schemes(api_type, api_key)
    else:
        # Default to mock API
        print("Fetching schemes from mock API...")
        print("Usage: python fetch_schemes_api.py <api_type> [api_key]")
        print("API types: mock, india_gov, custom")
        print()
        fetch_and_update_schemes('mock')
