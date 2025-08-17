# 🚀 Complete Setup Guide for Flask Feedback App

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Quick Setup (All-in-One)](#quick-setup-all-in-one)
3. [Detailed Setup by OS](#detailed-setup-by-os)
4. [Database Setup](#database-setup)
5. [Application Setup](#application-setup)
6. [Testing Setup](#testing-setup)
7. [Running Tests](#running-tests)
8. [Troubleshooting](#troubleshooting)
9. [Production Deployment](#production-deployment)

---

## 🖥️ System Requirements

### Minimum Requirements
- **OS**: Linux, macOS, or Windows 10+
- **Python**: 3.11 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Browser**: Chrome (for E2E tests)

### Recommended Requirements
- **OS**: Ubuntu 20.04+, macOS 12+, Windows 11
- **Python**: 3.12
- **RAM**: 8GB+
- **Storage**: 5GB free space
- **Browser**: Chrome 120+

---

## ⚡ Quick Setup (All-in-One)

### For Linux/macOS:
```bash
# 1. Clone the repository
git clone <repository-url>
cd simple_registration_app_v4.2-main

# 2. Run the setup script
chmod +x setup_all.sh
./setup_all.sh
```

### For Windows:
```cmd
# 1. Clone the repository
git clone <repository-url>
cd simple_registration_app_v4.2-main

# 2. Run the setup script
setup_all.bat
```

---

## 🔧 Detailed Setup by OS

### 🐧 Linux (Ubuntu/Debian)

#### 1. Install System Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL (optional, for production)
sudo apt install postgresql postgresql-contrib -y

# Install Chrome (for E2E tests)
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
sudo apt update
sudo apt install google-chrome-stable -y

# Install Git (if not installed)
sudo apt install git -y
```

#### 2. Clone and Setup Application
```bash
# Clone repository
git clone <repository-url>
cd simple_registration_app_v4.2-main

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-test.txt

# Setup environment
cp env.example .env
# Edit .env file with your settings
nano .env
```

### 🍎 macOS

#### 1. Install System Dependencies
```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.12

# Install PostgreSQL (optional)
brew install postgresql
brew services start postgresql

# Install Chrome (for E2E tests)
brew install --cask google-chrome

# Install Git (if not installed)
brew install git
```

#### 2. Clone and Setup Application
```bash
# Clone repository
git clone <repository-url>
cd simple_registration_app_v4.2-main

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-test.txt

# Setup environment
cp env.example .env
# Edit .env file with your settings
nano .env
```

### 🪟 Windows

#### 1. Install System Dependencies
```cmd
# Install Python from https://www.python.org/downloads/
# Make sure to check "Add Python to PATH" during installation

# Install Git from https://git-scm.com/download/win

# Install Chrome from https://www.google.com/chrome/

# Install PostgreSQL (optional) from https://www.postgresql.org/download/windows/
```

#### 2. Clone and Setup Application
```cmd
# Clone repository
git clone <repository-url>
cd simple_registration_app_v4.2-main

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-test.txt

# Setup environment
copy env.example .env
# Edit .env file with your settings
notepad .env
```

---

## 🗄️ Database Setup

### Option 1: SQLite (Development - Recommended for Testing)
```bash
# No additional setup needed - SQLite is included with Python
# The app will create the database automatically
```

### Option 2: PostgreSQL (Production)
```bash
# Using Docker (Recommended)
docker compose -f docker-compose.postgres.yml up -d

# Or manual installation
# Follow instructions in POSTGRES_SETUP.md
```

---

## 🚀 Application Setup

### 1. Initialize Database
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Initialize database (choose one method)
python setup_uuid_database.py  # Recommended for fresh installs
# OR
python init_db.py              # Legacy method
# OR
python manage.py init-db       # Flask CLI method
```

### 2. Create Admin User
```bash
# Create admin user
python manage.py create-admin
# Follow prompts to create admin account
```

### 3. Start the Application
```bash
# Development mode
python run.py

# Or using Flask CLI
flask run --host=0.0.0.0 --port=5000
```

### 4. Verify Installation
- Open browser and go to: `http://localhost:5000`
- You should see the home page
- Try registering a new user
- Login with admin credentials

---

## 🧪 Testing Setup

### 1. Install Testing Dependencies
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install testing dependencies
pip install -r requirements-test.txt

# Install additional dependencies if needed
pip install selenium webdriver-manager pytest-selenium
```

### 2. Verify Testing Setup
```bash
# Check if pytest is working
pytest --version

# Check if selenium is available
python -c "import selenium; print('Selenium version:', selenium.__version__)"

# Check if Chrome is available
python -c "from selenium import webdriver; print('Chrome driver available')"
```

---

## 🎯 Running Tests

### 1. Unit Tests
```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific unit test file
pytest tests/unit/test_models.py -v

# Run with coverage
pytest tests/unit/ --cov=app --cov-report=html
```

### 2. API Tests
```bash
# Run all API tests
pytest tests/api/ -v

# Run specific API test file
pytest tests/api/test_admin_workflows.py -v
```

### 3. E2E Tests (Make sure Flask app is running first!)

#### Start Flask App (in one terminal):
```bash
source venv/bin/activate
python run.py
```

#### Run E2E Tests (in another terminal):

##### Simple E2E Tests:
```bash
# Basic connectivity tests
pytest tests/e2e/test_simple_e2e.py -v
```

##### User Workflow Tests:
```bash
# User registration and login
pytest tests/e2e/test_user_workflows.py -v
```

##### Admin Workflow Tests:
```bash
# Admin dashboard and management
pytest tests/e2e/test_admin_workflows.py -v
```

##### Feedback Workflow Tests:
```bash
# Feedback submission and validation
pytest tests/e2e/test_feedback_workflows.py -v
```

##### Live App Tests (Headless):
```bash
# Live application testing
pytest tests/e2e/test_live_app.py -v
```

##### Visible Demo Tests (Watch browser automation):
```bash
# Visible browser automation (impressive for demos!)
pytest tests/e2e/test_visible_demo.py -v
```

##### Proper Flow Tests (Complete workflow):
```bash
# Complete application flow
pytest tests/e2e/test_proper_flow.py -v
```

##### Comprehensive Tests (All scenarios):
```bash
# All-in-one comprehensive testing
pytest tests/e2e/test_comprehensive_workflows.py -v
```

### 4. Run All Tests
```bash
# Run all tests (unit, API, E2E)
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

### 5. Using the E2E Test Runner Script
```bash
# Check if Flask app is running
python run_e2e_tests.py --check-app

# Run headless tests
python run_e2e_tests.py --mode headless

# Run visible tests (watch browser automation)
python run_e2e_tests.py --mode visible

# Run both modes
python run_e2e_tests.py --mode both

# Run specific test
python run_e2e_tests.py --test test_visible_registration_workflow
```

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Python/Environment Issues
```bash
# Check Python version
python --version

# Check virtual environment
which python  # Linux/macOS
where python  # Windows

# Recreate virtual environment if needed
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-test.txt
```

#### 2. Database Issues
```bash
# Reset database
rm -f instance/app.db  # SQLite
python setup_uuid_database.py

# Check database connection
python -c "from app import create_app; app = create_app(); print('Database OK')"
```

#### 3. Selenium/Chrome Issues
```bash
# Check Chrome installation
google-chrome --version  # Linux
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version  # macOS
# Windows: Check in Programs and Features

# Reinstall ChromeDriver
pip uninstall webdriver-manager
pip install webdriver-manager

# Test Selenium setup
python -c "
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get('https://www.google.com')
print('Selenium working!')
driver.quit()
"
```

#### 4. Flask App Issues
```bash
# Check if port 5000 is available
lsof -i :5000  # Linux/macOS
netstat -an | findstr :5000  # Windows

# Kill process using port 5000
kill -9 $(lsof -t -i:5000)  # Linux/macOS
# Windows: Use Task Manager

# Check Flask app logs
python run.py 2>&1 | tee app.log
```

#### 5. Import Issues
```bash
# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Install missing packages
pip install -r requirements.txt
pip install -r requirements-test.txt

# Check for conflicting packages
pip list | grep -E "(selenium|pytest|flask)"
```

---

## 🚀 Production Deployment

### 1. Environment Variables
```bash
# Copy production environment
cp env.example .env.production

# Edit production settings
nano .env.production

# Key production settings:
FLASK_ENV=production
SECRET_KEY=your-super-secret-key
DATABASE_URL=postgresql://user:pass@host:port/db
```

### 2. Database Setup (Production)
```bash
# Use PostgreSQL for production
docker compose -f docker-compose.postgres.yml up -d

# Or setup PostgreSQL manually
# Follow POSTGRES_SETUP.md
```

### 3. Security Checklist
- [ ] Change default admin password
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure rate limiting
- [ ] Set up monitoring

---

## 📊 Test Results and Reports

### View Test Coverage
```bash
# Generate HTML coverage report
pytest --cov=app --cov-report=html

# Open coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

### View Test Screenshots
```bash
# E2E tests save screenshots in test_screenshots/
ls test_screenshots/

# View latest screenshots
ls -la test_screenshots/ | tail -10
```

---

## 🎯 Quick Commands Reference

### Setup Commands
```bash
# Complete setup (Linux/macOS)
git clone <repo> && cd simple_registration_app_v4.2-main
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt -r requirements-test.txt
python setup_uuid_database.py
python run.py
```

### Test Commands
```bash
# Quick test run
pytest tests/unit/ -v

# E2E test (with app running)
pytest tests/e2e/test_simple_e2e.py -v

# All tests with coverage
pytest tests/ --cov=app --cov-report=html
```

### Development Commands
```bash
# Start development server
python run.py

# Run tests in background
pytest tests/ -v &

# Monitor logs
tail -f app.log
```

---

## 📞 Support

If you encounter issues:

1. **Check the troubleshooting section above**
2. **Review the logs**: `tail -f app.log`
3. **Check test screenshots**: `ls test_screenshots/`
4. **Verify environment**: `python -c "import sys; print(sys.path)"`
5. **Check dependencies**: `pip list`

### Common Error Messages and Solutions

| Error | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'selenium'` | `pip install selenium webdriver-manager` |
| `Connection refused` | Check if Flask app is running on port 5000 |
| `ChromeDriver not found` | `pip install --upgrade webdriver-manager` |
| `Database locked` | Restart Flask app, check for multiple instances |
| `Port 5000 already in use` | Kill process: `lsof -i :5000` then `kill -9 PID` |

---

**🎉 You're all set! The Flask Feedback App is now ready for development and testing on your machine.**
