# Testing Documentation

This document provides comprehensive information about testing the Flask Feedback Application.

## 📋 Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Writing Tests](#writing-tests)
- [Test Coverage](#test-coverage)
- [Testing Best Practices](#testing-best-practices)
- [Test Types](#test-types)

## 🎯 Overview

This application uses **pytest** as the primary testing framework with the following testing approach:

- **Unit Tests**: Test individual functions and classes in isolation
- **API Tests**: Test Flask routes and endpoints
- **E2E Tests**: Test complete user workflows (using Selenium)

## 📁 Test Structure

```
tests/
├── __init__.py                 # Makes tests a Python package
├── conftest.py                # Pytest configuration and fixtures
├── unit/                      # Unit tests
│   ├── __init__.py
│   ├── test_models.py         # Database model tests
│   ├── test_validation.py     # Form validation tests
│   └── test_utils.py          # Utility function tests
├── api/                       # API tests (future)
│   └── __init__.py
└── e2e/                       # End-to-end tests (future)
    └── __init__.py
```

## 🚀 Running Tests

### Prerequisites

1. **Activate Virtual Environment**:
   ```bash
   source venv/bin/activate
   ```

2. **Install Testing Dependencies**:
   ```bash
   pip install pytest pytest-cov pytest-flask factory-boy
   ```

### Basic Test Commands

**Run all tests**:
```bash
pytest
```

**Run tests with verbose output**:
```bash
pytest -v
```

**Run specific test file**:
```bash
pytest tests/unit/test_models.py
```

**Run specific test class**:
```bash
pytest tests/unit/test_models.py::TestUserModel
```

**Run specific test method**:
```bash
pytest tests/unit/test_models.py::TestUserModel::test_user_creation
```

**Run tests with coverage**:
```bash
pytest --cov=app --cov-report=html
```

**Run tests and show coverage in terminal**:
```bash
pytest --cov=app --cov-report=term-missing
```

## ✍️ Writing Tests

### Test File Naming Convention

- Test files should start with `test_`
- Test classes should start with `Test`
- Test methods should start with `test_`

### Example Test Structure

```python
"""
Unit tests for User model
"""
import pytest
from app.models import User

class TestUserModel:
    """Test User model functionality"""
    
    def test_user_creation(self, db_session):
        """Test creating a new user"""
        user = User(
            name='John Doe',
            email='john@example.com',
            password='TestPass123!'
        )
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.name == 'John Doe'
        assert user.email == 'john@example.com'
```

### Available Fixtures

The following fixtures are available in `conftest.py`:

- `app`: Flask application instance
- `client`: Test client for making requests
- `db_session`: Database session for testing
- `sample_user`: Pre-created user for testing
- `sample_admin`: Pre-created admin user for testing
- `sample_feedback`: Pre-created feedback for testing
- `sample_notification`: Pre-created notification for testing

### Using Fixtures

```python
def test_user_operations(self, db_session, sample_user):
    """Test user operations using fixtures"""
    # sample_user is already created and committed
    assert sample_user.id is not None
    assert sample_user.name == 'Test User'
```

## 📊 Test Coverage

### Running Coverage

```bash
# Generate HTML coverage report
pytest --cov=app --cov-report=html

# Show coverage in terminal
pytest --cov=app --cov-report=term-missing

# Generate XML report for CI/CD
pytest --cov=app --cov-report=xml
```

### Coverage Reports

- **HTML Report**: Generated in `htmlcov/` directory
- **Terminal Report**: Shows missing lines in terminal
- **XML Report**: For CI/CD integration

### Coverage Targets

- **Minimum Coverage**: 80%
- **Target Coverage**: 90%
- **Critical Paths**: 100%

## 🏆 Testing Best Practices

### 1. Test Organization

- **Arrange**: Set up test data and conditions
- **Act**: Execute the code being tested
- **Assert**: Verify the expected outcomes

```python
def test_user_registration(self, client):
    # Arrange
    user_data = {
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'TestPass123!'
    }
    
    # Act
    response = client.post('/auth/register', json=user_data)
    
    # Assert
    assert response.status_code == 200
    assert 'Account created' in response.json['message']
```

### 2. Test Isolation

- Each test should be independent
- Use fixtures for common setup
- Clean up after each test

### 3. Descriptive Test Names

- Use clear, descriptive test names
- Include what is being tested and expected outcome
- Use `test_` prefix for all test methods

### 4. Assertion Messages

- Provide clear assertion messages
- Use f-strings for dynamic messages

```python
assert user.is_approved() is True, f"User {user.email} should be approved"
```

### 5. Test Data Management

- Use factories for generating test data
- Keep test data realistic but minimal
- Use unique identifiers to avoid conflicts

## 🧪 Test Types

### Unit Tests

**Purpose**: Test individual functions and classes in isolation

**Examples**:
- Model validation methods
- Utility functions
- Form validation logic
- Password hashing/verification

**Location**: `tests/unit/`

### API Tests

**Purpose**: Test Flask routes and endpoints

**Examples**:
- User registration endpoint
- Login authentication
- Admin API endpoints
- Feedback submission

**Location**: `tests/api/` (future)

### End-to-End Tests

**Purpose**: Test complete user workflows

**Tools**: Selenium WebDriver

**Examples**:
- Complete user registration flow
- Admin approval workflow
- Feedback submission process
- Real-time notifications

**Location**: `tests/e2e/` (future)

## 🔧 Configuration

### Pytest Configuration

The `conftest.py` file contains:

- **App Fixture**: Creates isolated Flask app for each test
- **Database Fixture**: Uses SQLite in-memory database
- **Test Data Fixtures**: Pre-created test objects
- **Client Fixture**: Test client for API testing

### Environment Variables

Tests use the following configuration:

- `TESTING=True`: Enables test mode
- `SQLALCHEMY_DATABASE_URI`: SQLite in-memory database
- `WTF_CSRF_ENABLED=False`: Disables CSRF for testing
- `SECRET_KEY`: Test secret key

## 🚨 Common Issues

### Database Issues

**Problem**: Tests affecting each other
**Solution**: Use isolated database per test

**Problem**: Database not created
**Solution**: Ensure `db.create_all()` is called in app fixture

### Import Issues

**Problem**: Module not found
**Solution**: Ensure virtual environment is activated

**Problem**: App import error
**Solution**: Check `PYTHONPATH` includes project root

### Fixture Issues

**Problem**: Fixture not found
**Solution**: Check fixture is defined in `conftest.py`

**Problem**: Database session issues
**Solution**: Use `db_session` fixture for database operations

## 📈 Continuous Integration

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    - name: Run tests
      run: pytest --cov=app --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v1
```

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.0.x/testing/)
- [Factory Boy Documentation](https://factoryboy.readthedocs.io/)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)

## 🤝 Contributing

When adding new features:

1. **Write tests first** (TDD approach)
2. **Ensure all tests pass**
3. **Maintain coverage above 80%**
4. **Update this documentation** if needed

## 📞 Support

For testing questions or issues:

1. Check this documentation
2. Review existing test examples
3. Check pytest and Flask testing documentation
4. Create an issue with detailed description
