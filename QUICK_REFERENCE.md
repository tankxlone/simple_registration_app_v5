# 🚀 Quick Reference Card - Flask Feedback App

## ⚡ One-Command Setup

### Linux/macOS:
```bash
./setup_all.sh
```

### Windows:
```cmd
setup_all.bat
```

---

## 🎯 Essential Commands

### Start the App
```bash
# Linux/macOS
./start_app.sh
# or
source venv/bin/activate && python run.py

# Windows
start_app.bat
# or
venv\Scripts\activate.bat && python run.py
```

### Run Tests
```bash
# All tests
./run_tests.sh
# or
source venv/bin/activate && pytest tests/ -v

# Unit tests only
pytest tests/unit/ -v

# E2E tests (with app running)
./run_e2e_tests.sh
# or
python run_e2e_tests.py --mode visible
```

### Database Operations
```bash
# Initialize database
python setup_uuid_database.py

# Create admin user
python manage.py create-admin

# Reset database
rm -f instance/app.db && python setup_uuid_database.py
```

---

## 🌐 Access Information

- **Application URL**: http://localhost:5000
- **Admin Email**: admin@example.com
- **Admin Password**: AdminPass123!

---

## 🧪 Test Categories

| Test Type | Command | Description |
|-----------|---------|-------------|
| **Unit Tests** | `pytest tests/unit/` | Database models, validation |
| **API Tests** | `pytest tests/api/` | Flask routes, endpoints |
| **Simple E2E** | `pytest tests/e2e/test_simple_e2e.py` | Basic connectivity |
| **User Workflows** | `pytest tests/e2e/test_user_workflows.py` | Registration, login |
| **Admin Workflows** | `pytest tests/e2e/test_admin_workflows.py` | Admin dashboard |
| **Feedback Workflows** | `pytest tests/e2e/test_feedback_workflows.py` | Feedback submission |
| **Visible Demo** | `pytest tests/e2e/test_visible_demo.py` | Watch browser automation |
| **Comprehensive** | `pytest tests/e2e/test_comprehensive_workflows.py` | All scenarios |

---

## 🔧 Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: selenium` | `pip install selenium webdriver-manager` |
| `Port 5000 in use` | `lsof -i :5000` then `kill -9 PID` |
| `Database locked` | Restart Flask app |
| `ChromeDriver not found` | `pip install --upgrade webdriver-manager` |
| `Virtual env issues` | `rm -rf venv && python3 -m venv venv` |

### Quick Fixes
```bash
# Reinstall dependencies
pip install -r requirements.txt -r requirements-test.txt

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Test Selenium
python -c "import selenium; print('Selenium OK')"

# Test Flask app
python -c "from app import create_app; print('Flask OK')"
```

---

## 📊 Test Results

### View Coverage Report
```bash
pytest --cov=app --cov-report=html
# Open: htmlcov/index.html
```

### View Screenshots
```bash
ls test_screenshots/
# E2E tests save screenshots here
```

---

## 🎬 Demo Commands

### Watch Real-time Registration
```bash
python run_e2e_tests.py --test test_visible_registration_workflow
```

### Watch Real-time Navigation
```bash
python run_e2e_tests.py --test test_visible_navigation_workflow
```

### Fast Headless Testing
```bash
python run_e2e_tests.py --mode headless
```

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `COMPLETE_SETUP_GUIDE.md` | Detailed setup instructions |
| `setup_all.sh` | Linux/macOS setup script |
| `setup_all.bat` | Windows setup script |
| `requirements.txt` | Main dependencies |
| `requirements-test.txt` | Testing dependencies |
| `.env` | Environment configuration |
| `run_e2e_tests.py` | E2E test runner |

---

## 🚀 Production Checklist

- [ ] Change default admin password
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS
- [ ] Use PostgreSQL database
- [ ] Set up logging
- [ ] Configure rate limiting

---

**💡 Tip**: Always activate the virtual environment first: `source venv/bin/activate` (Linux/macOS) or `venv\Scripts\activate.bat` (Windows)
