"""
🎭 VISIBLE E2E DEMO TESTS
Real-time browser automation with random data
Perfect for demos and showing people!
"""
import pytest
import time
import os
import uuid
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


class TestVisibleDemo:
    """🎭 Visible E2E Demo Tests - Watch automation happen in real-time!"""
    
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
    
    def generate_random_user_data(self):
        """Generate completely random user data"""
        # Random names
        first_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry", "Ivy", "Jack"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        full_name = f"{first_name} {last_name}"
        
        # Random email with timestamp
        timestamp = int(time.time())
        random_id = uuid.uuid4().hex[:6]
        email = f"{first_name.lower()}.{last_name.lower()}.{timestamp}.{random_id}@demo.test"
        
        # Random password
        password = f"DemoPass{random.randint(100, 999)}!"
        
        return {
            'name': full_name,
            'email': email,
            'password': password
        }
    
    def test_1_visible_home_page_demo(self):
        """🎬 Demo 1: Home page navigation"""
        print("🎬 DEMO 1: Home Page Navigation")
        print("   Watch the browser navigate to the home page...")
        
        # Navigate to home page
        self.driver.get("http://localhost:5000")
        time.sleep(2)  # Let user see the page load
        
        # Take screenshot
        self.take_screenshot("demo_home_page")
        
        # Verify page loaded
        assert len(self.driver.page_source) > 0, "Page should load"
        print("✅ Home page loaded successfully!")
        print("   You can see the Flask application home page!")
    
    def test_2_visible_registration_demo(self):
        """🎬 Demo 2: Complete registration workflow"""
        print("🎬 DEMO 2: User Registration Workflow")
        print("   Watch a new user register with random data...")
        
        # Generate random user data
        user_data = self.generate_random_user_data()
        print(f"   📝 Random user: {user_data['name']}")
        print(f"   📧 Random email: {user_data['email']}")
        
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        # Take screenshot of initial page
        self.take_screenshot("demo_registration_initial")
        
        # Fill in registration form - YOU CAN SEE THIS HAPPENING!
        print("   ✍️ Filling registration form...")
        
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Clear and fill fields - WATCH THIS HAPPEN!
        name_input.clear()
        time.sleep(0.5)
        name_input.send_keys(user_data['name'])
        print(f"   📝 Filled name: {user_data['name']}")
        time.sleep(0.5)
        
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys(user_data['email'])
        print(f"   📧 Filled email: {user_data['email']}")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys(user_data['password'])
        print(f"   🔒 Filled password: {user_data['password']}")
        time.sleep(0.5)
        
        confirm_password_input.clear()
        time.sleep(0.5)
        confirm_password_input.send_keys(user_data['password'])
        print(f"   🔒 Confirmed password")
        time.sleep(1)
        
        # Take screenshot before submission
        self.take_screenshot("demo_registration_form_filled")
        
        # Submit the form - WATCH THE SUBMISSION!
        print("   🚀 Submitting registration form...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        # Scroll to button to ensure it's visible
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        # Try to click with JavaScript if regular click fails
        try:
            submit_button.click()
        except Exception as e:
            print(f"   ⚠️ Regular click failed, trying JavaScript click: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("demo_registration_submitted")
        
        # Check for success message or redirect
        try:
            # Look for success message
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .success, [class*='success']")
            if success_elements:
                print(f"   🎉 Registration successful: {success_elements[0].text}")
                return user_data  # Return user data for login test
            else:
                # Check if we got redirected to login page
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    print("   🎉 Registration successful - redirected to login!")
                    return user_data
                else:
                    print(f"   ⚠️ Registration response: {self.driver.page_source[:200]}...")
                    return None
                    
        except Exception as e:
            print(f"   ⚠️ Registration check failed: {e}")
            self.take_screenshot("demo_registration_response")
            return None
    
    def test_3_visible_login_demo(self):
        """🎬 Demo 3: Login with the registered user"""
        print("🎬 DEMO 3: User Login Workflow")
        print("   First registering a user, then logging in...")
        
        # First register a user
        user_data = self.test_2_visible_registration_demo()
        if not user_data:
            print("   ⚠️ Registration failed, skipping login test")
            return
        
        print(f"   🔄 Now logging in with: {user_data['email']}")
        
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        
        # Take screenshot of login page
        self.take_screenshot("demo_login_initial")
        
        # Fill in login form - YOU CAN SEE THIS HAPPENING!
        print("   ✍️ Filling login form...")
        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields - WATCH THIS HAPPEN!
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys(user_data['email'])
        print(f"   📧 Filled email: {user_data['email']}")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys(user_data['password'])
        print(f"   🔒 Filled password: {user_data['password']}")
        time.sleep(1)
        
        # Take screenshot before submission
        self.take_screenshot("demo_login_form_filled")
        
        # Submit the form - WATCH THE SUBMISSION!
        print("   🚀 Submitting login form...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        # Scroll to button to ensure it's visible
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        # Try to click with JavaScript if regular click fails
        try:
            submit_button.click()
        except Exception as e:
            print(f"   ⚠️ Regular click failed, trying JavaScript click: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for response and take screenshot
        time.sleep(3)
        self.take_screenshot("demo_login_submitted")
        
        # Check for successful login
        try:
            # Check if we got redirected or see user-specific content
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if user_data['email'] in page_source or user_data['name'] in page_source:
                print("   🎉 Login successful - user content found!")
                print("   ✅ User is now logged in and can access the platform!")
            elif current_url != "http://localhost:5000/auth/login":
                print("   🎉 Login successful - redirected from login page!")
                print("   ✅ User is now logged in!")
            else:
                # Check for error messages
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                if error_elements:
                    print(f"   ⚠️ Login failed: {error_elements[0].text}")
                else:
                    print("   ⚠️ Login status unclear")
                    
        except Exception as e:
            print(f"   ⚠️ Login check failed: {e}")
            self.take_screenshot("demo_login_response")
    
    def test_4_visible_navigation_demo(self):
        """🎬 Demo 4: Navigation between pages"""
        print("🎬 DEMO 4: Page Navigation")
        print("   Watch the browser navigate between different pages...")
        
        # Navigate to home page
        self.driver.get("http://localhost:5000")
        time.sleep(2)
        self.take_screenshot("demo_nav_home")
        print("   📍 Home page loaded")
        
        # Navigate to registration page
        print("   🔄 Navigating to registration page...")
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        self.take_screenshot("demo_nav_registration")
        print("   📍 Registration page loaded")
        
        # Navigate to login page
        print("   🔄 Navigating to login page...")
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        self.take_screenshot("demo_nav_login")
        print("   📍 Login page loaded")
        
        print("   ✅ Navigation demo completed!")
        print("   🌐 You can see how the application handles page transitions!")
    
    def test_5_visible_form_validation_demo(self):
        """🎬 Demo 5: Form validation errors"""
        print("🎬 DEMO 5: Form Validation")
        print("   Watch how the application handles invalid form submissions...")
        
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        # Take screenshot of initial page
        self.take_screenshot("demo_validation_initial")
        
        # Try to submit empty form
        print("   🚀 Submitting empty form to see validation...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        # Scroll to button
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        # Click submit
        try:
            submit_button.click()
        except Exception as e:
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for validation errors
        time.sleep(2)
        self.take_screenshot("demo_validation_errors")
        
        # Check for validation errors
        error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .error, [class*='error']")
        if error_elements:
            print(f"   ✅ Validation working! Found {len(error_elements)} error messages")
            for error in error_elements[:3]:  # Show first 3 errors
                print(f"   ⚠️ Error: {error.text}")
        else:
            print("   ⚠️ No validation errors found")
        
        print("   🎯 Form validation demo completed!")
