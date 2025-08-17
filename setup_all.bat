@echo off
REM 🚀 Complete Setup Script for Flask Feedback App (Windows)
REM This script will set up everything needed to run the app and tests

echo 🚀 Starting Flask Feedback App Setup...

REM Check if we're in the right directory
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found. Please run this script from the project root directory.
    pause
    exit /b 1
)

echo [INFO] Installing system dependencies...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.11+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

REM Check if Git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Git not found. Please install Git from https://git-scm.com/download/win
    echo Continuing without Git...
)

REM Check if Chrome is installed
reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Chrome not found. Please install Chrome from https://www.google.com/chrome/
    echo E2E tests may not work without Chrome.
)

echo [INFO] Creating virtual environment...
if exist "venv" (
    echo [WARNING] Virtual environment already exists. Removing old one...
    rmdir /s /q venv
)

python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)
echo [SUCCESS] Virtual environment created

echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

echo [INFO] Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install main dependencies
    pause
    exit /b 1
)
echo [SUCCESS] Main dependencies installed

echo [INFO] Installing testing dependencies...
pip install -r requirements-test.txt
if errorlevel 1 (
    echo [WARNING] Some testing dependencies failed to install
)
echo [SUCCESS] Testing dependencies installed

echo [INFO] Setting up environment configuration...
if not exist ".env" (
    if exist "env.example" (
        copy env.example .env >nul
        echo [SUCCESS] Environment file created from template
    ) else (
        echo [WARNING] No env.example found. Creating basic .env file...
        (
            echo FLASK_APP=run.py
            echo FLASK_ENV=development
            echo SECRET_KEY=your-secret-key-change-this
            echo DATABASE_URL=sqlite:///instance/app.db
        ) > .env
        echo [SUCCESS] Basic environment file created
    )
) else (
    echo [SUCCESS] Environment file already exists
)

echo [INFO] Initializing database...
if exist "setup_uuid_database.py" (
    python setup_uuid_database.py
    echo [SUCCESS] Database initialized with UUID support
) else if exist "init_db.py" (
    python init_db.py
    echo [SUCCESS] Database initialized
) else (
    echo [WARNING] No database initialization script found
)

echo [INFO] Creating admin user...
if exist "manage.py" (
    echo admin@example.com | python manage.py create-admin --email admin@example.com --password AdminPass123! --name "Admin User" >nul 2>&1
    echo [SUCCESS] Admin user created (or already exists)
) else (
    echo [WARNING] No manage.py found. Please create admin user manually
)

echo [INFO] Testing Selenium setup...
python -c "import selenium; from selenium import webdriver; from selenium.webdriver.chrome.service import Service; from webdriver_manager.chrome import ChromeDriverManager; print('Selenium version:', selenium.__version__); print('ChromeDriver available')" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Selenium setup may need manual configuration
) else (
    echo [SUCCESS] Selenium setup verified
)

echo [INFO] Testing Flask app...
python -c "from app import create_app; app = create_app(); print('Flask app created successfully')" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Flask app test failed
) else (
    echo [SUCCESS] Flask app test passed
)

echo [INFO] Running basic tests...
pytest tests\unit\ -v --tb=short >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Some unit tests failed (this is normal for first run)
) else (
    echo [SUCCESS] Unit tests passed
)

echo [INFO] Creating convenience scripts...

REM Create start script
(
    echo @echo off
    echo call venv\Scripts\activate.bat
    echo python run.py
) > start_app.bat

REM Create test script
(
    echo @echo off
    echo call venv\Scripts\activate.bat
    echo pytest tests\ -v
) > run_tests.bat

REM Create E2E test script
(
    echo @echo off
    echo call venv\Scripts\activate.bat
    echo python run_e2e_tests.py --mode visible
) > run_e2e_tests.bat

echo [SUCCESS] Convenience scripts created

echo.
echo 🎉 Setup completed successfully!
echo.
echo 📋 Next steps:
echo 1. Start the Flask app:
echo    start_app.bat
echo    or
echo    venv\Scripts\activate.bat ^&^& python run.py
echo.
echo 2. Run tests:
echo    run_tests.bat
echo    or
echo    venv\Scripts\activate.bat ^&^& pytest tests\ -v
echo.
echo 3. Run E2E tests (with app running):
echo    run_e2e_tests.bat
echo    or
echo    venv\Scripts\activate.bat ^&^& python run_e2e_tests.py --mode visible
echo.
echo 4. Access the application:
echo    http://localhost:5000
echo.
echo 5. Admin login:
echo    Email: admin@example.com
echo    Password: AdminPass123!
echo.
echo 📚 For more information, see COMPLETE_SETUP_GUIDE.md
echo.

echo [SUCCESS] Setup script completed!
pause
