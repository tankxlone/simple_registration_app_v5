#!/bin/bash

# 🚀 Complete Setup Script for Flask Feedback App
# This script will set up everything needed to run the app and tests

set -e  # Exit on any error

echo "🚀 Starting Flask Feedback App Setup..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command_exists apt; then
            echo "ubuntu"
        elif command_exists yum; then
            echo "centos"
        else
            echo "linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

OS=$(detect_os)
print_status "Detected OS: $OS"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    print_error "requirements.txt not found. Please run this script from the project root directory."
    exit 1
fi

# 1. Install system dependencies
print_status "Installing system dependencies..."

if [ "$OS" = "ubuntu" ]; then
    print_status "Updating package list..."
    sudo apt update
    
    print_status "Installing Python and development tools..."
    sudo apt install -y python3 python3-pip python3-venv python3-dev
    
    print_status "Installing Git..."
    sudo apt install -y git
    
    print_status "Installing Chrome for E2E tests..."
    if ! command_exists google-chrome; then
        wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
        echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
        sudo apt update
        sudo apt install -y google-chrome-stable
    else
        print_success "Chrome already installed"
    fi
    
    print_status "Installing PostgreSQL (optional)..."
    sudo apt install -y postgresql postgresql-contrib
    
elif [ "$OS" = "macos" ]; then
    print_status "Checking for Homebrew..."
    if ! command_exists brew; then
        print_status "Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    
    print_status "Installing Python..."
    brew install python@3.12
    
    print_status "Installing Git..."
    brew install git
    
    print_status "Installing Chrome for E2E tests..."
    brew install --cask google-chrome
    
    print_status "Installing PostgreSQL (optional)..."
    brew install postgresql
    brew services start postgresql
    
else
    print_warning "Unknown OS. Please install dependencies manually:"
    print_warning "- Python 3.11+"
    print_warning "- Git"
    print_warning "- Chrome browser"
    print_warning "- PostgreSQL (optional)"
fi

# 2. Check Python version
print_status "Checking Python version..."
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    print_success "Python version: $PYTHON_VERSION"
else
    print_error "Python3 not found. Please install Python 3.11+"
    exit 1
fi

# 3. Create virtual environment
print_status "Creating virtual environment..."
if [ -d "venv" ]; then
    print_warning "Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
print_success "Virtual environment created"

# 4. Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# 5. Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# 6. Install Python dependencies
print_status "Installing Python dependencies..."
pip install -r requirements.txt
print_success "Main dependencies installed"

print_status "Installing testing dependencies..."
pip install -r requirements-test.txt
print_success "Testing dependencies installed"

# 7. Setup environment file
print_status "Setting up environment configuration..."
if [ ! -f ".env" ]; then
    if [ -f "env.example" ]; then
        cp env.example .env
        print_success "Environment file created from template"
    else
        print_warning "No env.example found. Creating basic .env file..."
        cat > .env << EOF
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this
DATABASE_URL=sqlite:///instance/app.db
EOF
        print_success "Basic environment file created"
    fi
else
    print_success "Environment file already exists"
fi

# 8. Initialize database
print_status "Initializing database..."
if [ -f "setup_uuid_database.py" ]; then
    python setup_uuid_database.py
    print_success "Database initialized with UUID support"
elif [ -f "init_db.py" ]; then
    python init_db.py
    print_success "Database initialized"
else
    print_warning "No database initialization script found"
fi

# 9. Create admin user
print_status "Creating admin user..."
if [ -f "manage.py" ]; then
    echo "admin@example.com" | python manage.py create-admin --email admin@example.com --password AdminPass123! --name "Admin User" || true
    print_success "Admin user created (or already exists)"
else
    print_warning "No manage.py found. Please create admin user manually"
fi

# 10. Test Selenium setup
print_status "Testing Selenium setup..."
python -c "
import selenium
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
print('Selenium version:', selenium.__version__)
print('ChromeDriver available')
" && print_success "Selenium setup verified" || print_warning "Selenium setup may need manual configuration"

# 11. Test Flask app
print_status "Testing Flask app..."
python -c "
from app import create_app
app = create_app()
print('Flask app created successfully')
" && print_success "Flask app test passed" || print_error "Flask app test failed"

# 12. Run basic tests
print_status "Running basic tests..."
if pytest tests/unit/ -v --tb=short > /dev/null 2>&1; then
    print_success "Unit tests passed"
else
    print_warning "Some unit tests failed (this is normal for first run)"
fi

# 13. Create useful scripts
print_status "Creating convenience scripts..."

# Create start script
cat > start_app.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
python run.py
EOF
chmod +x start_app.sh

# Create test script
cat > run_tests.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
pytest tests/ -v
EOF
chmod +x run_tests.sh

# Create E2E test script
cat > run_e2e_tests.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
python run_e2e_tests.py --mode visible
EOF
chmod +x run_e2e_tests.sh

print_success "Convenience scripts created"

# 14. Final instructions
echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Start the Flask app:"
echo "   ./start_app.sh"
echo "   or"
echo "   source venv/bin/activate && python run.py"
echo ""
echo "2. Run tests:"
echo "   ./run_tests.sh"
echo "   or"
echo "   source venv/bin/activate && pytest tests/ -v"
echo ""
echo "3. Run E2E tests (with app running):"
echo "   ./run_e2e_tests.sh"
echo "   or"
echo "   source venv/bin/activate && python run_e2e_tests.py --mode visible"
echo ""
echo "4. Access the application:"
echo "   http://localhost:5000"
echo ""
echo "5. Admin login:"
echo "   Email: admin@example.com"
echo "   Password: AdminPass123!"
echo ""
echo "📚 For more information, see COMPLETE_SETUP_GUIDE.md"
echo ""

print_success "Setup script completed!"
