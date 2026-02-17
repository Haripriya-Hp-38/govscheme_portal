"""
CGI Bridge Script for GovScheme Portal
This script acts as a bridge between HTML forms and Python backend scripts

Usage:
Place this in a CGI-enabled directory and configure your web server to execute it.

For Apache:
1. Enable CGI module
2. Place this script in /cgi-bin/ or configure ScriptAlias
3. Make executable: chmod +x api_bridge.py

Example request from JavaScript:
fetch('/cgi-bin/api_bridge.py', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        script: 'register',
        data: {full_name: 'John', email: 'john@email.com', ...}
    })
})
"""

#!/usr/bin/env python
import sys
import json
import os
import importlib.util

# Add python_scripts to path
SCRIPT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'python_scripts')
sys.path.insert(0, SCRIPT_DIR)

# Enable CORS for development
print("Content-Type: application/json")
print("Access-Control-Allow-Origin: *")
print("Access-Control-Allow-Methods: POST, OPTIONS")
print("Access-Control-Allow-Headers: Content-Type")
print()  # Empty line required after headers

def execute_script(script_name, data):
    """
    Execute a Python script from python_scripts directory
    
    Args:
        script_name: Name of the script (without .py extension)
        data: JSON data to pass to the script
    
    Returns:
        JSON response from the script
    """
    try:
        # Map script names to files
        script_map = {
            'register': 'register.py',
            'login': 'login.py',
            'apply_scheme': 'apply_scheme.py',
            'track_status': 'track_status.py',
            'profile': 'profile.py',
            'fetch_schemes': 'fetch_schemes_api.py',
            'update_age': 'update_age_notifications.py'
        }
        
        if script_name not in script_map:
            return {'success': False, 'error': 'Invalid script name'}
        
        script_file = script_map[script_name]
        script_path = os.path.join(SCRIPT_DIR, script_file)
        
        if not os.path.exists(script_path):
            return {'success': False, 'error': f'Script not found: {script_file}'}
        
        # Load the script module
        spec = importlib.util.spec_from_file_location(script_name, script_path)
        module = importlib.util.module_from_spec(spec)
        
        # Redirect stdout to capture script output
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        # Redirect stdin to provide input data
        old_stdin = sys.stdin
        sys.stdin = io.StringIO(json.dumps(data))
        
        try:
            # Execute the script
            spec.loader.exec_module(module)
            
            # Get the output
            output = sys.stdout.getvalue()
            
            # Try to parse as JSON
            try:
                result = json.loads(output)
                return result
            except json.JSONDecodeError:
                return {'success': True, 'output': output}
        
        finally:
            # Restore stdout and stdin
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    except Exception as e:
        return {'success': False, 'error': str(e)}

def main():
    """Main function to handle CGI requests"""
    try:
        # Handle OPTIONS request (CORS preflight)
        if os.environ.get('REQUEST_METHOD') == 'OPTIONS':
            return
        
        # Read POST data
        content_length = int(os.environ.get('CONTENT_LENGTH', 0))
        
        if content_length == 0:
            print(json.dumps({'success': False, 'error': 'No data provided'}))
            return
        
        post_data = sys.stdin.read(content_length)
        request_data = json.loads(post_data)
        
        # Get script name and data
        script_name = request_data.get('script')
        data = request_data.get('data', {})
        
        if not script_name:
            print(json.dumps({'success': False, 'error': 'Script name required'}))
            return
        
        # Execute the requested script
        result = execute_script(script_name, data)
        
        # Return the result
        print(json.dumps(result))
    
    except Exception as e:
        print(json.dumps({'success': False, 'error': str(e)}))

if __name__ == '__main__':
    main()
