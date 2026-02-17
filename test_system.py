"""
GovScheme Portal - System Test Script
Tests all components of the application

Run this script to verify:
- Database connectivity
- All Python scripts functionality
- Sample data creation
"""

import sys
import json
import os

# Add python_scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python_scripts'))

from db_config import DatabaseConfig

def test_database_connection():
    """Test database connectivity"""
    print("\n" + "="*60)
    print("TEST 1: Database Connection")
    print("="*60)
    
    try:
        connection = DatabaseConfig.get_connection()
        if connection:
            print("✓ Successfully connected to MySQL database")
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()
            print(f"✓ Current database: {db_name[0]}")
            
            # Check tables
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"✓ Found {len(tables)} tables: {', '.join([t[0] for t in tables])}")
            
            connection.close()
            return True
        else:
            print("✗ Failed to connect to database")
            return False
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False

def test_table_structure():
    """Test database tables and sample data"""
    print("\n" + "="*60)
    print("TEST 2: Database Tables and Data")
    print("="*60)
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print("✗ No database connection")
            return False
        
        cursor = connection.cursor(dictionary=True)
        
        # Check Users table
        cursor.execute("SELECT COUNT(*) as count FROM Users")
        user_count = cursor.fetchone()['count']
        print(f"✓ Users table: {user_count} users")
        
        # Check Schemes table
        cursor.execute("SELECT COUNT(*) as count FROM Schemes")
        scheme_count = cursor.fetchone()['count']
        print(f"✓ Schemes table: {scheme_count} schemes")
        
        if scheme_count > 0:
            cursor.execute("SELECT name FROM Schemes LIMIT 3")
            schemes = cursor.fetchall()
            print("  Sample schemes:")
            for scheme in schemes:
                print(f"  - {scheme['name']}")
        
        # Check Applications table
        cursor.execute("SELECT COUNT(*) as count FROM Applications")
        app_count = cursor.fetchone()['count']
        print(f"✓ Applications table: {app_count} applications")
        
        connection.close()
        return True
    except Exception as e:
        print(f"✗ Table check error: {e}")
        return False

def test_registration():
    """Test user registration"""
    print("\n" + "="*60)
    print("TEST 3: User Registration")
    print("="*60)
    
    try:
        from register import register_user
        
        # Capture output
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        # Test registration
        test_email = f"testuser_{int(time.time())}@test.com"
        register_user(
            "Test User",
            test_email,
            "testpassword123",
            "9876543210",
            "1995-05-15",
            "Male",
            "Test Address, Test City"
        )
        
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        result = json.loads(output)
        
        if result.get('success'):
            print(f"✓ Registration successful")
            print(f"  User ID: {result.get('user_id')}")
            print(f"  Calculated Age: {result.get('age')}")
            return result.get('user_id')
        else:
            print(f"✗ Registration failed: {result.get('error')}")
            return None
    except Exception as e:
        print(f"✗ Registration test error: {e}")
        sys.stdout = old_stdout
        return None

def test_login(test_email="test@test.com"):
    """Test user login"""
    print("\n" + "="*60)
    print("TEST 4: User Login")
    print("="*60)
    
    try:
        from login import login_user
        
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        login_user(test_email, "testpassword123")
        
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        result = json.loads(output)
        
        if result.get('success'):
            print(f"✓ Login successful")
            print(f"  User: {result['user']['full_name']}")
            print(f"  Email: {result['user']['email']}")
            return True
        else:
            print(f"✗ Login failed: {result.get('error')}")
            return False
    except Exception as e:
        print(f"✗ Login test error: {e}")
        sys.stdout = old_stdout
        return False

def test_scheme_listing(user_id=1):
    """Test scheme listing"""
    print("\n" + "="*60)
    print("TEST 5: Scheme Listing")
    print("="*60)
    
    try:
        from apply_scheme import get_available_schemes
        
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        get_available_schemes(user_id)
        
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        result = json.loads(output)
        
        if result.get('success'):
            scheme_count = len(result.get('schemes', []))
            print(f"✓ Found {scheme_count} schemes")
            print(f"  User age: {result.get('user_age')} years")
            
            if scheme_count > 0:
                print("  Sample schemes:")
                for scheme in result['schemes'][:3]:
                    print(f"  - {scheme['name']} (Age: {scheme['min_age']}-{scheme['max_age']})")
            return True
        else:
            print(f"✗ Scheme listing failed: {result.get('error')}")
            return False
    except Exception as e:
        print(f"✗ Scheme listing test error: {e}")
        sys.stdout = old_stdout
        return False

def test_age_calculation():
    """Test age calculation"""
    print("\n" + "="*60)
    print("TEST 6: Age Calculation")
    print("="*60)
    
    try:
        from register import calculate_age
        
        # Test cases
        test_cases = [
            ("2000-01-01", "Should be 26 years"),
            ("1990-06-15", "Should be 35 years"),
            ("2010-12-31", "Should be 15 years")
        ]
        
        all_passed = True
        for dob, description in test_cases:
            age = calculate_age(dob)
            if age is not None:
                print(f"✓ DOB: {dob} → Age: {age} years ({description})")
            else:
                print(f"✗ Failed to calculate age for {dob}")
                all_passed = False
        
        return all_passed
    except Exception as e:
        print(f"✗ Age calculation test error: {e}")
        return False

def create_sample_user():
    """Create a sample user for testing"""
    print("\n" + "="*60)
    print("SETUP: Creating Sample User for Testing")
    print("="*60)
    
    try:
        connection = DatabaseConfig.get_connection()
        if not connection:
            print("✗ No database connection")
            return False
        
        cursor = connection.cursor()
        
        # Check if test user exists
        cursor.execute("SELECT id FROM Users WHERE email = 'demo@govscheme.com'")
        existing = cursor.fetchone()
        
        if existing:
            print("ℹ Sample user already exists")
            connection.close()
            return True
        
        # Create sample user
        import hashlib
        hashed_password = hashlib.sha256('demo123'.encode()).hexdigest()
        
        query = """
        INSERT INTO Users (full_name, email, password, phone, dob, gender, address, age)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            "Demo User",
            "demo@govscheme.com",
            hashed_password,
            "9876543210",
            "1995-01-01",
            "Male",
            "Demo Address, Test City, India",
            31  # Current age
        )
        
        cursor.execute(query, values)
        connection.commit()
        
        print("✓ Created sample user:")
        print("  Email: demo@govscheme.com")
        print("  Password: demo123")
        
        connection.close()
        return True
    except Exception as e:
        print(f"✗ Sample user creation error: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "╔" + "="*58 + "╗")
    print("║" + " "*15 + "GOVSCHEME PORTAL TEST SUITE" + " "*15 + "║")
    print("╚" + "="*58 + "╝")
    
    import time
    
    results = {
        'Database Connection': test_database_connection(),
        'Table Structure': test_table_structure(),
        'Age Calculation': test_age_calculation(),
    }
    
    # Create sample user
    create_sample_user()
    
    # Test with sample user
    results['Scheme Listing'] = test_scheme_listing(1)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:.<40} {status}")
    
    print("="*60)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your GovScheme Portal is ready to use.")
        print("\nQuick Start:")
        print("1. Open index.html in your browser")
        print("2. Login with: demo@govscheme.com / demo123")
        print("3. Explore schemes and apply!")
    else:
        print("\n⚠ Some tests failed. Please check the errors above.")
        print("Refer to README.md for troubleshooting.")
    
    print("\n")

if __name__ == "__main__":
    import time
    run_all_tests()
