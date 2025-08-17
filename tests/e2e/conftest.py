"""
E2E Test Configuration with Selenium WebDriver
Provides browser automation setup for end-to-end testing
"""
import pytest
import os
import tempfile
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from app import create_app, db
from app.models import User


@pytest.fixture(scope="session")
def app():
    """Create and configure a test app instance for E2E testing."""
    # Create a temporary file for the test database
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'e2e-test-secret-key',
        'SERVER_NAME': 'localhost:5000'  # For URL generation
    })
    
    # Create the database and load test data
    with app.app_context():
        db.create_all()
        
        # Create test admin user
        admin = User(
            name='E2E Admin',
            email='admin@e2e.test',
            role='admin',
            approval_status='approved'
        )
        admin.set_password('AdminPass123!')
        db.session.add(admin)
        
        # Create test regular user
        user = User(
            name='E2E User',
            email='user@e2e.test',
            role='user',
            approval_status='approved'
        )
        user.set_password('UserPass123!')
        db.session.add(user)
        
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope="session")
def live_server(app):
    """Start the Flask app in a separate thread for E2E testing."""
    from threading import Thread
    import time
    
    def run_server():
        app.run(host='localhost', port=5000, debug=False, use_reloader=False)
    
    server_thread = Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    # Wait for server to start
    time.sleep(2)
    
    yield app
    
    # Server will be killed when the thread ends


@pytest.fixture
def chrome_driver():
    """Create Chrome WebDriver with optimal settings for testing."""
    chrome_options = Options()
    
    # Headless mode for CI/CD (can be disabled for debugging)
    if not os.getenv('E2E_DEBUG'):
        chrome_options.add_argument('--headless')
    
    # Performance and stability options
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-extensions')
    chrome_options.add_argument('--disable-plugins')
    chrome_options.add_argument('--disable-images')  # Faster loading
    
    # Security options
    chrome_options.add_argument('--disable-web-security')
    chrome_options.add_argument('--allow-running-insecure-content')
    
    # User agent
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Set timeouts
    driver.implicitly_wait(10)
    driver.set_page_load_timeout(30)
    
    yield driver
    
    # Cleanup
    driver.quit()


@pytest.fixture
def firefox_driver():
    """Create Firefox WebDriver with optimal settings for testing."""
    firefox_options = FirefoxOptions()
    
    # Headless mode for CI/CD
    if not os.getenv('E2E_DEBUG'):
        firefox_options.add_argument('--headless')
    
    # Performance options
    firefox_options.add_argument('--width=1920')
    firefox_options.add_argument('--height=1080')
    
    # Create driver
    service = Service(GeckoDriverManager().install())
    driver = webdriver.Firefox(service=service, options=firefox_options)
    
    # Set timeouts
    driver.implicitly_wait(10)
    driver.set_page_load_timeout(30)
    
    yield driver
    
    # Cleanup
    driver.quit()


@pytest.fixture
def driver(chrome_driver):
    """Default WebDriver (Chrome). Can be overridden for cross-browser testing."""
    return chrome_driver


@pytest.fixture
def screenshot_dir():
    """Create directory for test screenshots."""
    screenshot_dir = os.path.join(os.getcwd(), 'test_screenshots')
    os.makedirs(screenshot_dir, exist_ok=True)
    return screenshot_dir


def take_screenshot(driver, name, screenshot_dir):
    """Take a screenshot and save it to the screenshot directory."""
    timestamp = int(time.time())
    filename = f"{name}_{timestamp}.png"
    filepath = os.path.join(screenshot_dir, filename)
    driver.save_screenshot(filepath)
    return filepath


@pytest.fixture(autouse=True)
def screenshot_on_failure(request, driver, screenshot_dir):
    """Automatically take screenshots on test failures."""
    yield
    
    # Check if test failed
    if request.node.rep_call.failed:
        test_name = request.node.name
        screenshot_path = take_screenshot(driver, f"FAILED_{test_name}", screenshot_dir)
        print(f"\nScreenshot saved: {screenshot_path}")


# Hook for pytest to capture test results
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
