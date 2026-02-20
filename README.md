# 🏛️ GovScheme Portal - Government Welfare Schemes Platform

A comprehensive full-stack web application that helps Indian citizens discover, apply for, and track government welfare schemes. Built with Python, MySQL, HTML/CSS/JavaScript, and integrated with WhatsApp notifications.

## 📋 Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [API Integration](#api-integration)
- [WhatsApp Notifications](#whatsapp-notifications)
- [Database Schema](#database-schema)
- [Python Scripts](#python-scripts)
- [Troubleshooting](#troubleshooting)

## ✨ Features

### User Features
- **User Registration & Authentication**: Secure registration with password hashing
- **Automatic Age Calculation**: Age is calculated from DOB and updated automatically
- **Scheme Discovery**: Browse government schemes filtered by eligibility
- **One-Click Application**: Apply for eligible schemes with a single click
- **Application Tracking**: Monitor application status in real-time
- **Profile Management**: Update personal information and view statistics
- **WhatsApp Notifications**: Get notified when eligible for new schemes

### Admin Features
- **Scheme Management**: Schemes are stored in MySQL database
- **API Integration**: Fetch latest schemes from government APIs
- **Age Update Automation**: Daily/periodic age updates for all users
- **Notification System**: Automated WhatsApp notifications via Twilio

## 🛠️ Technology Stack

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with CSS variables, gradients, and animations
- **JavaScript (ES6+)**: Dynamic functionality and form validation

### Backend
- **Python 3.x**: Pure Python scripts (no Flask/Django framework)
- **MySQL**: Relational database for data storage
- **mysql-connector-python**: Database connectivity

### External APIs
- **Government Schemes API**: Fetch latest scheme data
- **Twilio API**: WhatsApp notifications
- **WhatsApp Cloud API**: Alternative notification method
  
website link:http://localhost:5000

## 📁 Project Structure

```
govscheme_portal/
│
├── index.html                  # Homepage
├── register.html               # User registration page
├── login.html                  # User login page
├── apply_scheme.html           # Browse and apply for schemes
├── track_status.html           # Track application status
├── profile.html                # User profile management
│
├── css/
│   └── style.css              # Modern CSS styling
│
├── js/
│   └── script.js              # JavaScript functionality
│
├── python_scripts/
│   ├── db_config.py           # Database configuration
│   ├── register.py            # User registration handler
│   ├── login.py               # User authentication
│   ├── apply_scheme.py        # Scheme application handler
│   ├── track_status.py        # Application tracking
│   ├── profile.py             # Profile management
│   ├── fetch_schemes_api.py   # API integration for schemes
│   └── update_age_notifications.py  # Age update & notifications
│
├── database.sql               # Database schema and sample data
└── README.md                  # This file
```

## 📦 Prerequisites

Before setting up the application, ensure you have the following installed:

### Required Software
1. **Python 3.x** (3.7 or higher)
   - Download from: https://www.python.org/downloads/
   - Verify: `python --version`

2. **MySQL Server** (5.7 or higher)
   - Download from: https://dev.mysql.com/downloads/mysql/
   - Verify: `mysql --version`

3. **Web Browser** (Chrome, Firefox, Edge, or Safari)

### Required Python Packages
Install the following packages:

```bash
pip install mysql-connector-python requests twilio
```

**Package Details:**
- `mysql-connector-python`: MySQL database connectivity
- `requests`: HTTP requests for API integration
- `twilio`: WhatsApp notifications (optional)

## 🚀 Installation & Setup

### Step 1: Clone/Download the Project

Download or clone the project to your local machine:

```bash
cd C:\Users\Dell\.gemini\antigravity\scratch\govscheme_portal
```

### Step 2: Install Python Dependencies

Open Command Prompt/Terminal in the project directory and run:

```bash
pip install mysql-connector-python requests twilio
```

### Step 3: Set Up MySQL Database

1. **Start MySQL Server**
   - On Windows: Open MySQL Workbench or use Command Prompt
   - On Linux/Mac: `sudo service mysql start`

2. **Create Database**
   
   Open MySQL client:
   ```bash
   mysql -u root -p
   ```
   
   Then run the database schema:
   ```bash
   mysql -u root -p < database.sql
   ```
   
   Or manually execute the SQL file in MySQL Workbench.

3. **Verify Database Creation**
   ```sql
   USE govscheme_portal;
   SHOW TABLES;
   ```
   
   You should see: `Users`, `Schemes`, `Applications`

### Step 4: Configure Database Connection

1. Open `python_scripts/db_config.py`

2. Update the database credentials:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',          # Your MySQL username
    'password': 'your_password',  # Your MySQL password
    'database': 'govscheme_portal',
    'port': 3306
}
```

### Step 5: Test Database Connection

Run a test script to verify database connectivity:

```bash
cd python_scripts
python -c "from db_config import DatabaseConfig; conn = DatabaseConfig.get_connection(); print('✓ Database connected!' if conn else '✗ Connection failed')"
```

## ⚙️ Configuration

### WhatsApp Notifications Setup (Optional)

#### Option 1: Twilio (Recommended for Testing)

1. **Create Twilio Account**
   - Sign up at: https://www.twilio.com/try-twilio
   - Get free trial credits

2. **Get Credentials**
   - Account SID
   - Auth Token
   - WhatsApp Sandbox Number (for testing)

3. **Configure in Python**
   
   Open `python_scripts/update_age_notifications.py` and update:

```python
TWILIO_CONFIG = {
    'account_sid': 'YOUR_ACCOUNT_SID',
    'auth_token': 'YOUR_AUTH_TOKEN',
    'whatsapp_from': 'whatsapp:+14155238886',
    'enabled': True  # Set to True after configuration
}
```

#### Option 2: WhatsApp Cloud API

1. **Set Up WhatsApp Business**
   - Visit: https://developers.facebook.com/docs/whatsapp/cloud-api
   - Create a Business App

2. **Get Access Token**
   - Phone Number ID
   - Access Token

3. **Configure in Python**

```python
WHATSAPP_CLOUD_CONFIG = {
    'access_token': 'YOUR_ACCESS_TOKEN',
    'phone_number_id': 'YOUR_PHONE_NUMBER_ID',
    'enabled': True
}
```

### API Integration Setup

The application supports multiple government scheme APIs:

1. **India Open Government Data Platform**
   - Visit: https://data.gov.in/
   - Register for API key
   - Update in `fetch_schemes_api.py`

2. **Mock API (For Testing)**
   - No setup required
   - Uses JSONPlaceholder by default

## 🎯 Running the Application

### Method 1: Direct HTML Opening (For Frontend Only)

Simply open `index.html` in a web browser:

```bash
# On Windows
start index.html

# On Mac
open index.html

# On Linux
xdg-open index.html
```

**Note:** This method uses simulated data. For full functionality with Python scripts, see Method 2.

### Method 2: Using Python HTTP Server (Recommended)

1. **Start HTTP Server**

```bash
# Python 3
python -m http.server 8000
```

2. **Open in Browser**

Navigate to: `http://localhost:8000`

### Method 3: Integration with Backend Server

For production use, you'll need to integrate Python scripts with a web server:

**Options:**
- Use CGI with Apache
- Create a simple Flask/Django wrapper (optional)
- Use serverless functions (AWS Lambda, Google Cloud Functions)

### Running Background Tasks

#### Update Ages Daily

Set up a scheduled task to run daily:

**Windows (Task Scheduler):**
```bash
python python_scripts/update_age_notifications.py full
```

**Linux/Mac (Cron Job):**
```bash
0 0 * * * cd /path/to/project && python python_scripts/update_age_notifications.py full
```

#### Fetch Schemes from API

Update schemes periodically:

```bash
python python_scripts/fetch_schemes_api.py mock
```

For real API:
```bash
python python_scripts/fetch_schemes_api.py india_gov YOUR_API_KEY
```

## 📖 Usage Guide

### For Users

1. **Registration**
   - Navigate to Register page
   - Fill in all required details
   - Age is calculated automatically from DOB
   - Submit to create account

2. **Login**
   - Enter email and password
   - Access your dashboard

3. **Browse Schemes**
   - Go to "Apply for Scheme"
   - View schemes you're eligible for
   - Filter by category or search

4. **Apply for Schemes**
   - Click "Apply Now" on any eligible scheme
   - Application is submitted instantly

5. **Track Applications**
   - Go to "Track Status"
   - View all your applications
   - Check status updates

6. **Manage Profile**
   - Update personal information
   - View application statistics

### For Administrators

#### Manual Testing of Python Scripts

**Test Registration:**
```bash
cd python_scripts
echo '{"full_name":"Test User","email":"test@example.com","password":"password123","phone":"9876543210","dob":"1990-01-01","gender":"Male","address":"Test Address"}' | python register.py
```

**Test Login:**
```bash
echo '{"email":"test@example.com","password":"password123"}' | python login.py
```

**Test Scheme Listing:**
```bash
echo '{"action":"list","user_id":1}' | python apply_scheme.py
```

**Update Ages:**
```bash
python update_age_notifications.py update_ages
```

**Send Notifications:**
```bash
python update_age_notifications.py notify
```

## 🔌 API Integration

### Government Schemes API

The application fetches schemes from external APIs. To integrate:

1. **Choose an API Source**
   - India Open Data Platform (https://data.gov.in/)
   - Custom government API
   - Mock API for testing

2. **Configure API Endpoint**
   
   Edit `fetch_schemes_api.py`:

```python
API_ENDPOINTS = {
    'india_gov': 'https://api.data.gov.in/resource/YOUR_RESOURCE_ID'
}
```

3. **Transform API Response**

Implement the transformation function:

```python
def transform_india_gov_data(data):
    schemes = []
    for record in data['records']:
        scheme = {
            'name': record['scheme_name'],
            'description': record['description'],
            'category': record['category'],
            'eligibility': record['eligibility'],
            'min_age': record['min_age'],
            'max_age': record['max_age']
        }
        schemes.append(scheme)
    return schemes
```

## 📱 WhatsApp Notifications

### Notification Triggers

Users receive WhatsApp notifications when:

1. **Age Update**: When user's age increases and new schemes become available
2. **New Schemes**: When API fetches new schemes matching user's profile
3. **Application Updates**: When application status changes (optional)

### Message Format

```
Hello [User Name],

Good news! You are now eligible for the following government schemes:

- Pradhan Mantri Awas Yojana
- Ayushman Bharat
- PM-KISAN

Visit GovScheme Portal to apply now!

This is an automated message from GovScheme Portal.
```

### Preventing Duplicate Notifications

The system uses `last_notification_date` in the Users table to ensure:
- Users receive notifications only once per day
- No duplicate notifications for the same schemes

## 🗄️ Database Schema

### Users Table
- `id`: Primary key
- `full_name`: User's full name
- `email`: Unique email (login credential)
- `password`: Hashed password (SHA-256)
- `phone`: Phone number for notifications
- `dob`: Date of birth
- `gender`: Gender
- `address`: Complete address
- `age`: Calculated age (auto-updated)
- `last_notification_date`: Last notification sent date
- `created_at`, `updated_at`: Timestamps

### Schemes Table
- `id`: Primary key
- `name`: Scheme name
- `description`: Detailed description
- `category`: Scheme category
- `eligibility`: Eligibility criteria
- `min_age`, `max_age`: Age requirements
- `application_deadline`: Deadline (if any)
- `api_source`: Source of scheme data
- `created_at`, `updated_at`: Timestamps

### Applications Table
- `id`: Primary key
- `user_id`: Foreign key to Users
- `scheme_id`: Foreign key to Schemes
- `status`: Pending/Approved/Rejected/Under Review
- `applied_on`: Application timestamp
- `updated_at`: Last update timestamp

## 🐍 Python Scripts

### Core Scripts

1. **db_config.py**: Database connection management
2. **register.py**: User registration with password hashing
3. **login.py**: User authentication
4. **apply_scheme.py**: Scheme application and listing
5. **track_status.py**: Application tracking
6. **profile.py**: Profile management
7. **fetch_schemes_api.py**: API integration
8. **update_age_notifications.py**: Age updates and notifications

### Script Usage

All scripts accept JSON input via stdin or command-line arguments:

**Example:**
```bash
# Via stdin
echo '{"email":"user@example.com","password":"pass123"}' | python login.py

# Via command line
python login.py user@example.com pass123
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Database Connection Failed

**Problem:** Cannot connect to MySQL database

**Solutions:**
- Verify MySQL server is running: `mysql --version`
- Check database credentials in `db_config.py`
- Ensure database exists: `SHOW DATABASES;`
- Check firewall settings

#### 2. Module Not Found Error

**Problem:** `ModuleNotFoundError: No module named 'mysql'`

**Solution:**
```bash
pip install mysql-connector-python
```

#### 3. Age Not Updating

**Problem:** User age remains static

**Solution:**
- Run age update script manually:
  ```bash
  python python_scripts/update_age_notifications.py update_ages
  ```
- Set up scheduled task for daily execution

#### 4. WhatsApp Notifications Not Working

**Problem:** Notifications not being sent

**Solutions:**
- Verify Twilio credentials are correct
- Check `enabled` flag is set to `True`
- For sandbox, ensure recipient number is verified
- Check Twilio console for error logs

#### 5. Schemes Not Loading

**Problem:** No schemes displayed on Apply page

**Solutions:**
- Check if schemes exist in database: `SELECT * FROM Schemes;`
- Run API fetch script: `python fetch_schemes_api.py mock`
- Verify user is logged in (check browser console)

### Getting Help

If you encounter issues:

1. Check the browser console for JavaScript errors (F12)
2. Check Python script output for error messages
3. Verify all prerequisites are installed
4. Review database logs
5. Ensure all file paths are correct

## 📝 License

This project is created for educational purposes. Feel free to use and modify as needed.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Add more government APIs
- Implement email notifications
- Add document upload for applications
- Create admin dashboard
- Add more security features
- Implement multi-language support

## 📞 Support

For questions or issues:
- Check the Troubleshooting section
- Review Python script documentation
- Check database schema

---

**Made with ❤️ for the people of India**

*Last Updated: February 16, 2026*
