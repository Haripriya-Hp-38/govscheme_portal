# 🚀 Flask Application Quick Start Guide

## Running GovScheme Portal with Flask

The `app.py` file provides a complete Flask web server that connects your HTML frontend with the Python backend scripts.

## Prerequisites

1. **Python 3.x** installed
2. **MySQL Server** running
3. **Database** created (run `database.sql`)

## Setup Instructions

### 1. Install Dependencies

```bash
cd C:\Users\Dell\.gemini\antigravity\scratch\govscheme_portal
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- Flask-CORS (cross-origin requests)
- mysql-connector-python (database)
- requests (API calls)
- twilio (WhatsApp notifications)

### 2. Configure Database

Edit `python_scripts/db_config.py` with your MySQL credentials:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',  # ← Change this
    'database': 'govscheme_portal',
    'port': 3306
}
```

### 3. Create Database

```bash
mysql -u root -p < database.sql
```

### 4. Run the Flask Application

```bash
python app.py
```

You should see:

```
============================================================
🏛️  GovScheme Portal - Flask Application Server
============================================================

📍 Server starting...
🌐 Access the application at: http://localhost:5000
📊 API endpoints available at: http://localhost:5000/api/*

⚡ Press Ctrl+C to stop the server

============================================================
```

### 5. Access the Application

Open your web browser and go to:

**http://localhost:5000**

## 🎯 Features with Flask

### ✅ What Works Now:

1. **User Registration** - Real database storage
2. **User Login** - Actual authentication
3. **Browse Schemes** - Fetched from database
4. **Apply for Schemes** - Applications stored in database
5. **Track Status** - Real-time application tracking
6. **Profile Management** - Update user information

### 🌐 Available API Endpoints

#### User Operations
- `POST /api/register` - Register new user
- `POST /api/login` - User login
- `POST /api/logout` - User logout

#### Schemes
- `POST /api/schemes/list` - Get available schemes for user
- `POST /api/schemes/apply` - Apply for a scheme

#### Applications
- `POST /api/applications/list` - Get user's applications
- `POST /api/applications/details` - Get application details

#### Profile
- `POST /api/profile/get` - Get user profile
- `POST /api/profile/update` - Update user profile

#### Admin Operations
- `POST /api/admin/fetch-schemes` - Fetch schemes from API
- `POST /api/admin/update-ages` - Update all user ages
- `POST /api/admin/send-notifications` - Send WhatsApp notifications

#### Testing
- `GET /api/test/database` - Test database connection

## 🧪 Testing the API

### Test Database Connection

Open browser and go to: **http://localhost:5000/api/test/database**

You should see:
```json
{
  "success": true,
  "database": "Connected",
  "users": 0,
  "schemes": 8,
  "applications": 0
}
```

### Test Registration (Using curl or Postman)

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "email": "test@example.com",
    "password": "password123",
    "phone": "9876543210",
    "dob": "1990-01-01",
    "gender": "Male",
    "address": "Test Address"
  }'
```

### Test Login

```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

## 📱 Using the Web Interface

### 1. Register a New User
- Go to: http://localhost:5000/register.html
- Fill in all details
- Click "Register"

### 2. Login
- Go to: http://localhost:5000/login.html
- Enter email and password
- Click "Login"

### 3. Browse Schemes
- After login, you'll be redirected to Apply Scheme page
- View schemes you're eligible for
- Click "Apply Now" to apply

### 4. Track Applications
- Click "Track Status" in navigation
- View all your applications
- See status updates

### 5. Manage Profile
- Click "Profile" in navigation
- Update your information
- View application statistics

## 🔧 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
pip install Flask Flask-CORS
```

### Issue: "Database connection failed"

**Solutions:**
1. Check if MySQL is running
2. Verify credentials in `db_config.py`
3. Ensure database exists: `SHOW DATABASES;`

### Issue: "Port 5000 already in use"

**Solution:** Change the port in `app.py`:
```python
app.run(port=5001)  # Use a different port
```

### Issue: "CORS errors in browser console"

**Solution:** Flask-CORS is already configured in `app.py`, but ensure you're accessing via `http://localhost:5000` not `file://`

## 🌟 Development Mode

The app runs in debug mode by default:
- Auto-reloads on code changes
- Shows detailed error messages
- Interactive debugger in browser

**For Production:** Change in `app.py`:
```python
app.run(debug=False)  # Disable debug mode
```

## 📊 Monitoring

Watch the Flask console for:
- Incoming requests
- API calls
- Database queries
- Errors and warnings

Example output:
```
127.0.0.1 - - [16/Feb/2026 19:30:15] "POST /api/register HTTP/1.1" 200 -
127.0.0.1 - - [16/Feb/2026 19:30:20] "POST /api/login HTTP/1.1" 200 -
127.0.0.1 - - [16/Feb/2026 19:30:25] "POST /api/schemes/list HTTP/1.1" 200 -
```

## 🚀 Next Steps

1. ✅ Register a test user
2. ✅ Login and browse schemes
3. ✅ Apply for a scheme
4. ✅ Track your application
5. ✅ Update your profile

## 📝 Notes

- **Sessions:** User sessions are managed server-side by Flask
- **Security:** Change `app.secret_key` in production
- **Database:** All data is stored in MySQL
- **API:** RESTful API with JSON responses
- **Frontend:** HTML pages served by Flask

## 🎉 You're Ready!

Your Flask application is now fully functional with:
- ✅ Real database integration
- ✅ Working authentication
- ✅ Live scheme browsing
- ✅ Application tracking
- ✅ Profile management

---

**Enjoy using GovScheme Portal with Flask! 🏛️**
