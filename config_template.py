# GovScheme Portal Configuration Template
# Copy this file to config.py and update with your settings

# ================================
# DATABASE CONFIGURATION
# ================================

DATABASE = {
    'host': 'localhost',
    'user': 'root',              # Your MySQL username
    'password': '',              # Your MySQL password  
    'database': 'govscheme_portal',
    'port': 3306
}

# ================================
# TWILIO WHATSAPP CONFIGURATION
# ================================
# Sign up at: https://www.twilio.com/try-twilio

TWILIO = {
    'enabled': False,                    # Set to True after configuration
    'account_sid': '',                   # Your Twilio Account SID
    'auth_token': '',                    # Your Twilio Auth Token
    'whatsapp_from': 'whatsapp:+14155238886',  # Twilio sandbox number
}

# ================================
# WHATSAPP CLOUD API CONFIGURATION
# ================================
# Alternative to Twilio
# Sign up at: https://developers.facebook.com/docs/whatsapp/cloud-api

WHATSAPP_CLOUD = {
    'enabled': False,                    # Set to True after configuration
    'access_token': '',                  # Your access token
    'phone_number_id': '',               # Your phone number ID
}

# ================================
# GOVERNMENT SCHEMES API
# ================================
# Configure API endpoints for fetching scheme data

API_SOURCES = {
    'mock': {
        'enabled': True,
        'url': 'https://jsonplaceholder.typicode.com/posts'
    },
    'india_gov': {
        'enabled': False,
        'url': 'https://api.data.gov.in/resource/',
        'api_key': '',                   # Register at data.gov.in
        'resource_id': ''                # Specific dataset ID
    },
    'custom': {
        'enabled': False,
        'url': 'http://localhost:5000/api/schemes'
    }
}

# ================================
# APPLICATION SETTINGS
# ================================

APP = {
    'name': 'GovScheme Portal',
    'version': '1.0.0',
    'debug': True,                       # Set to False in production
    'auto_age_update': True,             # Automatically update user ages
    'age_update_interval': 'daily',      # daily, weekly, monthly
    'notification_enabled': False,       # Enable notifications
}

# ================================
# SECURITY SETTINGS
# ================================

SECURITY = {
    'password_min_length': 6,
    'session_timeout': 3600,             # Session timeout in seconds
    'max_login_attempts': 5,
    'enable_email_verification': False,
}

# ================================
# ADVANCED SETTINGS
# ================================

ADVANCED = {
    'log_level': 'INFO',                 # DEBUG, INFO, WARNING, ERROR
    'cache_enabled': False,
    'backup_enabled': False,
    'backup_interval': 'weekly',
}

# ================================
# NOTIFICATION TEMPLATES
# ================================

NOTIFICATION_TEMPLATES = {
    'age_eligibility': """
Hello {user_name},

Good news! You are now eligible for the following government schemes:

{scheme_list}

Visit GovScheme Portal to apply now!

This is an automated message from GovScheme Portal.
    """,
    
    'new_scheme': """
Hello {user_name},

A new government scheme has been added that matches your profile:

Scheme: {scheme_name}
Category: {scheme_category}
Description: {scheme_description}

Apply now at GovScheme Portal!
    """,
    
    'application_update': """
Hello {user_name},

Your application status has been updated:

Scheme: {scheme_name}
New Status: {status}

Check your dashboard for more details.
    """
}
