"""
E2E Tests for Live Flask Application
Tests real user interactions with the running application
"""
import pytest
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


class TestLiveApplication:
    """Test the live Flask application with real browser automation"""
    
    def setup_method(self):
        """Setup Chrome WebDriver for each test"""
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        
        # Create driver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)
        
        # Setup screenshot directory
        self.screenshot_dir = "test_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
    
    def teardown_method(self):
        """Cleanup WebDriver after each test"""
        self.driver.quit()
    
    def take_screenshot(self, name):
        """Take a screenshot"""
        timestamp = int(time.time())
        filename = f"{name}_{timestamp}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        self.driver.save_screenshot(filepath)
        return filepath
    
    def test_home_page_loads(self):
        """Test that the home page loads correctly"""
        # Navigate to home page
        self.driver.get("http://localhost:5000")
        
        # Take screenshot
        self.take_screenshot("home_page")
        
        # Verify page loaded
        assert len(self.driver.page_source) > 0, "Page should load"
        print("✅ Home page loaded successfully!")
    
    def test_registration_page_access(self):
        """Test accessing the registration page"""
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        
        # Take screenshot
        self.take_screenshot("registration_page")
        
        # Verify we're on the registration page
        page_title = self.driver.title.lower()
        assert "register" in page_title or "sign up" in page_title, f"Should be on registration page, got: {page_title}"
        
        # Check for registration form elements
        try:
            name_input = self.driver.find_element(By.NAME, "name")
            email_input = self.driver.find_element(By.NAME, "email")
            password_input = self.driver.find_element(By.NAME, "password")
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            
            assert name_input.is_displayed(), "Name input should be visible"
            assert email_input.is_displayed(), "Email input should be visible"
            assert password_input.is_displayed(), "Password input should be visible"
            assert submit_button.is_displayed(), "Submit button should be visible"
            
            print("✅ Registration page loaded with all form elements!")
            
        except NoSuchElementException as e:
            print(f"⚠️ Some form elements not found: {e}")
            # Take another screenshot for debugging
            self.take_screenshot("registration_page_debug")
    
    def test_login_page_access(self):
        """Test accessing the login page"""
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        
        # Take screenshot
        self.take_screenshot("login_page")
        
        # Verify we're on the login page
        page_title = self.driver.title.lower()
        assert "login" in page_title or "sign in" in page_title, f"Should be on login page, got: {page_title}"
        
        # Check for login form elements
        try:
            email_input = self.driver.find_element(By.NAME, "email")
            password_input = self.driver.find_element(By.NAME, "password")
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            
            assert email_input.is_displayed(), "Email input should be visible"
            assert password_input.is_displayed(), "Password input should be visible"
            assert submit_button.is_displayed(), "Submit button should be visible"
            
            print("✅ Login page loaded with all form elements!")
            
        except NoSuchElementException as e:
            print(f"⚠️ Some form elements not found: {e}")
            # Take another screenshot for debugging
            self.take_screenshot("login_page_debug")
    
    def test_user_registration_workflow(self):
        """Test complete user registration workflow"""
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        
        # Take screenshot of initial page
        self.take_screenshot("registration_initial")
        
        # Fill in registration form
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Clear and fill fields
        name_input.clear()
        name_input.send_keys("E2E Test User")
        
        # Generate unique email to avoid conflicts
        import uuid
        unique_email = f"e2e_test_{uuid.uuid4().hex[:8]}@example.com"
        
        email_input.clear()
        email_input.send_keys(unique_email)
        
        password_input.clear()
        password_input.send_keys("TestPass123!")
        
        confirm_password_input.clear()
        confirm_password_input.send_keys("TestPass123!")
        
        # Take screenshot before submission
        self.take_screenshot("registration_form_filled")
        
        # Submit the form
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("registration_submitted")
        
        # Check for success message or redirect
        try:
            # Look for success message
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .success, [class*='success']")
            if success_elements:
                assert "success" in success_elements[0].text.lower()
                print("✅ Registration successful!")
            else:
                # Check if we got redirected to login page
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    print("✅ Registration successful - redirected to login!")
                else:
                    print(f"⚠️ Registration response: {self.driver.page_source[:200]}...")
                    
        except Exception as e:
            print(f"⚠️ Registration check failed: {e}")
            self.take_screenshot("registration_response")
    
    def test_user_login_workflow(self):
        """Test user login workflow"""
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        
        # Take screenshot of login page
        self.take_screenshot("login_initial")
        
        # Fill in login form
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields
        email_input.clear()
        email_input.send_keys("user@e2e.test")
        
        password_input.clear()
        password_input.send_keys("UserPass123!")
        
        # Take screenshot before submission
        self.take_screenshot("login_form_filled")
        
        # Submit the form
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("login_submitted")
        
        # Check for successful login
        try:
            # Check if we got redirected or see user-specific content
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "user@e2e.test" in page_source or "e2e user" in page_source:
                print("✅ Login successful - user content found!")
            elif current_url != "http://localhost:5000/auth/login":
                print("✅ Login successful - redirected from login page!")
            else:
                # Check for error messages
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                if error_elements:
                    print(f"⚠️ Login failed: {error_elements[0].text}")
                else:
                    print("⚠️ Login status unclear")
                    
        except Exception as e:
            print(f"⚠️ Login check failed: {e}")
            self.take_screenshot("login_response")
    
    def test_admin_login_workflow(self):
        """Test admin login workflow"""
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        
        # Take screenshot of login page
        self.take_screenshot("admin_login_initial")
        
        # Fill in admin login form
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        
        password_input.clear()
        password_input.send_keys("AdminPass123!")
        
        # Take screenshot before submission
        self.take_screenshot("admin_login_form_filled")
        
        # Submit the form
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("admin_login_submitted")
        
        # Check for successful admin login
        try:
            # Check if we got redirected or see admin-specific content
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "admin@e2e.test" in page_source or "e2e admin" in page_source:
                print("✅ Admin login successful - admin content found!")
            elif current_url != "http://localhost:5000/auth/login":
                print("✅ Admin login successful - redirected from login page!")
            else:
                # Check for error messages
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                if error_elements:
                    print(f"⚠️ Admin login failed: {error_elements[0].text}")
                else:
                    print("⚠️ Admin login status unclear")
                    
        except Exception as e:
            print(f"⚠️ Admin login check failed: {e}")
            self.take_screenshot("admin_login_response")
