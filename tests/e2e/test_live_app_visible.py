"""
E2E Tests for Live Flask Application - VISIBLE BROWSER
Tests real user interactions with the running application
YOU CAN SEE THE BROWSER WINDOW AND ACTIONS HAPPENING!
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


class TestLiveApplicationVisible:
    """Test the live Flask application with VISIBLE browser automation"""
    
    def setup_method(self):
        """Setup Chrome WebDriver for each test - VISIBLE BROWSER"""
        # Setup Chrome options - NO HEADLESS MODE!
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # COMMENTED OUT - Browser will be visible!
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1200,800')  # Larger window to see better
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        
        # Create driver - VISIBLE BROWSER!
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)
        
        # Setup screenshot directory
        self.screenshot_dir = "test_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
        print("🌐 Browser window is now VISIBLE - you can watch the automation!")
    
    def teardown_method(self):
        """Cleanup WebDriver after each test"""
        time.sleep(2)  # Pause to see final state
        self.driver.quit()
    
    def take_screenshot(self, name):
        """Take a screenshot"""
        timestamp = int(time.time())
        filename = f"{name}_{timestamp}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        self.driver.save_screenshot(filepath)
        return filepath
    
    def test_visible_registration_workflow(self):
        """Test complete user registration workflow - VISIBLE BROWSER"""
        print("🎬 Starting VISIBLE registration test...")
        
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        print("📍 Navigated to registration page")
        time.sleep(1)  # Pause to see the page load
        
        # Take screenshot of initial page
        self.take_screenshot("visible_registration_initial")
        
        # Fill in registration form - YOU CAN SEE THIS HAPPENING!
        print("✍️ Filling registration form...")
        
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Clear and fill fields - WATCH THIS HAPPEN!
        name_input.clear()
        time.sleep(0.5)  # Pause to see clearing
        name_input.send_keys("Visible Test User")
        print("📝 Filled name field")
        time.sleep(0.5)  # Pause to see typing
        
        # Generate unique email to avoid conflicts
        import uuid
        unique_email = f"visible_test_{uuid.uuid4().hex[:8]}@example.com"
        
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys(unique_email)
        print(f"📧 Filled email field: {unique_email}")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys("TestPass123!")
        print("🔒 Filled password field")
        time.sleep(0.5)
        
        confirm_password_input.clear()
        time.sleep(0.5)
        confirm_password_input.send_keys("TestPass123!")
        print("🔒 Filled confirm password field")
        time.sleep(1)  # Pause to see all fields filled
        
        # Take screenshot before submission
        self.take_screenshot("visible_registration_form_filled")
        
        # Submit the form - WATCH THE SUBMISSION!
        print("🚀 Submitting registration form...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        # Scroll to button to ensure it's visible
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)  # Wait for scroll to complete
        
        # Try to click with JavaScript if regular click fails
        try:
            submit_button.click()
        except Exception as e:
            print(f"⚠️ Regular click failed, trying JavaScript click: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for response and take screenshot
        time.sleep(3)  # Longer wait to see the response
        self.take_screenshot("visible_registration_submitted")
        
        print("✅ Registration test completed!")
        
        # Check for success message or redirect
        try:
            # Look for success message
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .success, [class*='success']")
            if success_elements:
                print(f"🎉 Registration successful: {success_elements[0].text}")
            else:
                # Check if we got redirected to login page
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    print("🎉 Registration successful - redirected to login!")
                else:
                    print(f"⚠️ Registration response: {self.driver.page_source[:200]}...")
                    
        except Exception as e:
            print(f"⚠️ Registration check failed: {e}")
            self.take_screenshot("visible_registration_response")
    
    def test_visible_login_workflow(self):
        """Test user login workflow - VISIBLE BROWSER"""
        print("🎬 Starting VISIBLE login test...")
        
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        print("📍 Navigated to login page")
        time.sleep(1)
        
        # Take screenshot of login page
        self.take_screenshot("visible_login_initial")
        
        # Fill in login form - YOU CAN SEE THIS HAPPENING!
        print("✍️ Filling login form...")
        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields - WATCH THIS HAPPEN!
        # Use existing test user for login
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys("user@e2e.test")
        print("📧 Filled email field with existing user")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys("UserPass123!")
        print("🔒 Filled password field")
        time.sleep(1)
        
        # Take screenshot before submission
        self.take_screenshot("visible_login_form_filled")
        
        # Submit the form - WATCH THE SUBMISSION!
        print("🚀 Submitting login form...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        # Scroll to button to ensure it's visible
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)  # Wait for scroll to complete
        
        # Try to click with JavaScript if regular click fails
        try:
            submit_button.click()
        except Exception as e:
            print(f"⚠️ Regular click failed, trying JavaScript click: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("visible_login_submitted")
        
        print("✅ Login test completed!")
        
        # Check for successful login
        try:
            # Check if we got redirected or see user-specific content
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "user@e2e.test" in page_source or "e2e user" in page_source:
                print("🎉 Login successful - user content found!")
            elif current_url != "http://localhost:5000/auth/login":
                print("🎉 Login successful - redirected from login page!")
            else:
                # Check for error messages
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                if error_elements:
                    print(f"⚠️ Login failed: {error_elements[0].text}")
                else:
                    print("⚠️ Login status unclear")
                    
        except Exception as e:
            print(f"⚠️ Login check failed: {e}")
            self.take_screenshot("visible_login_response")
    
    def test_visible_navigation_workflow(self):
        """Test navigation between pages - VISIBLE BROWSER"""
        print("🎬 Starting VISIBLE navigation test...")
        
        # Navigate to home page
        self.driver.get("http://localhost:5000")
        print("📍 Navigated to home page")
        time.sleep(2)
        self.take_screenshot("visible_home_page")
        
        # Navigate to registration page
        print("🔄 Navigating to registration page...")
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        self.take_screenshot("visible_registration_page")
        
        # Navigate to login page
        print("🔄 Navigating to login page...")
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        self.take_screenshot("visible_login_page")
        
        print("✅ Navigation test completed!")
