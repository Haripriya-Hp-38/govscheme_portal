# 🚀 QUICK START GUIDE - GovScheme Portal

Get the application up and running in 5 minutes!

## Prerequisites Checklist

Before starting, make sure you have:
- [ ] Python 3.7 or higher installed
- [ ] MySQL Server installed and running
- [ ] A web browser

## Step-by-Step Setup

### 1️⃣ Install Python Dependencies (1 minute)

Open Command Prompt/Terminal in the project directory:

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed mysql-connector-python-8.0.33 requests-2.28.0 twilio-8.0.0
```

### 2️⃣ Set Up MySQL Database (2 minutes)

**Option A: Using MySQL Command Line**

```bash
mysql -u root -p < database.sql
```

Enter your MySQL password when prompted.

**Option B: Using MySQL Workbench**

1. Open MySQL Workbench
2. Connect to your MySQL server
3. File → Open SQL Script → Select `database.sql`
4. Click Execute (⚡ lightning icon)

**Verify:**
```sql
USE govscheme_portal;
SHOW TABLES;
```

You should see: `Users`, `Schemes`, `Applications`

### 3️⃣ Configure Database Connection (30 seconds)

Edit `python_scripts/db_config.py`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',              # ← Change if needed
    'password': 'your_password',  # ← Enter your MySQL password
    'database': 'govscheme_portal',
    'port': 3306
}
```

### 4️⃣ Test Database Connection (15 seconds)

```bash
cd python_scripts
python -c "from db_config import DatabaseConfig; conn = DatabaseConfig.get_connection(); print('✓ Connected!' if conn else '✗ Failed')"
```

### 5️⃣ Start the Application (30 seconds)

**Method 1: Simple (Open HTML file directly)**

```bash
# Navigate to project directory
cd C:\Users\Dell\.gemini\antigravity\scratch\govscheme_portal

# Open in browser (Windows)
start index.html

# Or double-click index.html in File Explorer
```

**Method 2: Using Python Server (Recommended)**

```bash
python -m http.server 8000
```

Then open: **http://localhost:8000**

## ✅ Verify Installation

### Test 1: Homepage Loads

- Open `index.html` or `http://localhost:8000`
- You should see the GovScheme Portal homepage with purple gradient

### Test 2: Database Has Sample Data

```sql
SELECT COUNT(*) FROM Schemes;
```

Should return 8 sample schemes.

### Test 3: Registration Works

1. Click "Register" in navigation
2. Fill in the form with test data
3. Submit

**To test via Python script:**

```bash
cd python_scripts
echo {"full_name":"Test User","email":"test@test.com","password":"test123","phone":"9876543210","dob":"1995-01-01","gender":"Male","address":"Test"} | python register.py
```

Expected output:
```json
{"success": true, "message": "Registration successful", "user_id": 1, "age": 31}
```

## 🎯 Next Steps

### Create Your First User

1. **Via Web Interface:**
   - Go to Register page
   - Fill in your details
   - Submit

2. **Via Python Script (for testing):**
   ```bash
   cd python_scripts
   python register.py "John Doe" "john@example.com" "password123" "9876543210" "1990-01-01" "Male" "123 Main St"
   ```

### Login and Explore

1. Login with your credentials
2. Browse available schemes
3. Apply for a scheme
4. Track your application status

## 🔧 Common Quick Fixes

### "Can't connect to MySQL"

```bash
# Check if MySQL is running
mysql --version

# Start MySQL service (Windows)
net start mysql

# Or restart in MySQL Workbench
```

### "Module not found"

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### "Database not found"

```bash
# Recreate database
mysql -u root -p -e "DROP DATABASE IF EXISTS govscheme_portal;"
mysql -u root -p < database.sql
```

## 📱 Optional: Set Up WhatsApp Notifications

### Quick Twilio Setup (5 minutes)

1. **Sign up for Twilio:**
   https://www.twilio.com/try-twilio

2. **Get sandbox number:**
   - Go to WhatsApp Sandbox
   - Send "join <your-code>" to the number shown

3. **Update credentials:**
   
   Edit `python_scripts/update_age_notifications.py`:

   ```python
   TWILIO_CONFIG = {
       'account_sid': 'ACxxxx',  # From Twilio Console
       'auth_token': 'xxxx',     # From Twilio Console
       'whatsapp_from': 'whatsapp:+14155238886',
       'enabled': True
   }
   ```

4. **Test notification:**
   ```bash
   cd python_scripts
   python update_age_notifications.py notify
   ```

## 🎓 Usage Tips

### Test the Complete Flow

1. **Register** → Create account with your DOB
2. **Login** → Access your dashboard
3. **Browse Schemes** → See eligible schemes
4. **Apply** → Submit application
5. **Track Status** → View your applications
6. **Profile** → Update information

### Run Background Tasks

**Update ages daily:**
```bash
python python_scripts/update_age_notifications.py full
```

**Fetch new schemes:**
```bash
python python_scripts/fetch_schemes_api.py mock
```

## 🆘 Need Help?

### Check These First:

1. **Browser Console** (F12) - Check for JavaScript errors
2. **Python Output** - Read error messages carefully
3. **MySQL Logs** - Check database connection issues
4. **README.md** - Full documentation

### Quick Diagnostic

```bash
# Test all components
cd python_scripts

# Test database
python -c "from db_config import DatabaseConfig; print('DB OK' if DatabaseConfig.get_connection() else 'DB FAILED')"

# Check schemes in database
mysql -u root -p govscheme_portal -e "SELECT COUNT(*) as total_schemes FROM Schemes;"

# Test registration
echo '{"full_name":"Test","email":"test@test.com","password":"test","phone":"9999999999","dob":"2000-01-01","gender":"Male","address":"Test"}' | python register.py
```

## 🎉 You're Ready!

Your GovScheme Portal is now set up and ready to use!

### What You Can Do Now:

✅ Register users
✅ Login and manage profile
✅ Browse government schemes
✅ Apply for schemes
✅ Track application status
✅ Update ages automatically
✅ (Optional) Send WhatsApp notifications

### Next Steps:

- Customize the schemes in the database
- Set up real government API integration
- Configure WhatsApp notifications
- Deploy to a web server
- Add more features!

---

**Enjoy using GovScheme Portal! 🏛️**

For detailed documentation, see **README.md**
