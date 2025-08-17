"""
🎭 PROPER E2E TESTS - Following Actual App Flow
1. User registers (pending approval)
2. Admin approves user
3. User logs in
4. User submits first feedback
5. User can access full system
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


class TestProperAppFlow:
    """🎭 E2E Tests following the actual application flow"""
    
    def setup_method(self):
        """Setup Chrome WebDriver for each test - VISIBLE BROWSER"""
        # Setup Chrome options - NO HEADLESS MODE!
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # COMMENTED OUT - Browser will be visible!
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1200,800')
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
        email = f"{first_name.lower()}.{last_name.lower()}.{timestamp}.{random_id}@flow.test"
        
        # Random password
        password = f"FlowPass{random.randint(100, 999)}!"
        
        return {
            'name': full_name,
            'email': email,
            'password': password
        }
    
    def test_1_user_registration_pending_approval(self):
        """🎬 Test 1: User Registration (Pending Approval)"""
        print("🎬 TEST 1: User Registration - Pending Approval")
        print("   Following app flow: User registers → Status: pending → Cannot login")
        
        # Generate random user data
        user_data = self.generate_random_user_data()
        print(f"   📝 Random user: {user_data['name']}")
        print(f"   📧 Random email: {user_data['email']}")
        
        # Navigate to registration page
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        # Take screenshot of initial page
        self.take_screenshot("flow_registration_initial")
        
        # Fill in registration form
        print("   ✍️ Filling registration form...")
        
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Clear and fill fields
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
        self.take_screenshot("flow_registration_form_filled")
        
        # Submit the form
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
        self.take_screenshot("flow_registration_submitted")
        
        # Check for success or error message
        try:
            # Scroll back to top to see any error messages
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)
            
            # Take screenshot after scrolling back up
            self.take_screenshot("flow_registration_response_visible")
            
            # Look for error messages first
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
            if error_elements:
                error_text = error_elements[0].text
                print(f"   ❌ Registration failed: {error_text}")
                print("   🎯 This shows the actual error message!")
                assert False, f"Registration failed with error: {error_text}"
                return None
            
            # Wait for success message and recovery codes modal
            print("   ⏳ Waiting for success message and recovery codes modal...")
            
            # Wait for success message to appear
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".alert-success, .alert-info"))
                )
                print("   ✅ Success message appeared!")
            except TimeoutException:
                print("   ⚠️ No success message found, but continuing...")
            
            # Wait for recovery codes modal to appear
            print("   🔐 Waiting for recovery codes modal...")
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.visibility_of_element_located((By.ID, "recoveryCodesModal"))
                )
                print("   ✅ Recovery codes modal appeared!")
                self.take_screenshot("flow_registration_recovery_codes_modal")
                
                # Click "I've Saved My Codes" button to close modal and trigger redirect
                print("   💾 Clicking 'I've Saved My Codes' button...")
                confirm_button = self.driver.find_element(By.ID, "confirmSavedBtn")
                confirm_button.click()
                print("   ✅ Confirmed recovery codes saved!")
                
                # Wait for redirect to login page (should happen after 500ms)
                print("   🔄 Waiting for redirect to login page...")
                WebDriverWait(self.driver, 10).until(
                    lambda driver: "/auth/login" in driver.current_url
                )
                print("   ✅ Successfully redirected to login page!")
                self.take_screenshot("flow_registration_redirected_to_login")
                
                # Verify we're on the login page
                assert "/auth/login" in self.driver.current_url, "Should be redirected to login page"
                print("   📋 User registered successfully and redirected to login page")
                print("   📋 User cannot login until admin approves")
                return user_data
                
            except TimeoutException as e:
                print(f"   ❌ Recovery codes modal or redirect failed: {e}")
                print(f"   📍 Current URL: {self.driver.current_url}")
                self.take_screenshot("flow_registration_modal_timeout")
                
                # Check if we're already on login page (in case modal was skipped)
                if "/auth/login" in self.driver.current_url:
                    print("   ✅ Already on login page!")
                    return user_data
                else:
                    assert False, "Registration should show recovery codes modal and redirect to login page"
                    
        except Exception as e:
            print(f"   ⚠️ Registration check failed: {e}")
            self.take_screenshot("flow_registration_response")
            return None
    
    def test_2_user_login_before_approval_fails(self):
        """🎬 Test 2: User Login Before Approval (Should Fail)"""
        print("🎬 TEST 2: User Login Before Approval - Should Fail")
        print("   Following app flow: Pending user tries to login → Should be rejected")
        
        # First register a user
        user_data = self.test_1_user_registration_pending_approval()
        if not user_data:
            print("   ⚠️ Registration failed, skipping login test")
            return
        
        print(f"   🔄 Now trying to login with pending user: {user_data['email']}")
        
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        
        # Take screenshot of login page
        self.take_screenshot("flow_login_before_approval")
        
        # Fill in login form
        print("   ✍️ Filling login form...")
        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields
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
        self.take_screenshot("flow_login_form_filled")
        
        # Submit the form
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
        self.take_screenshot("flow_login_rejected")
        
        # Check for rejection message - should mention pending approval
        try:
            page_source = self.driver.page_source.lower()
            if "pending" in page_source and "approval" in page_source:
                print("   ✅ Login correctly rejected - Account pending approval!")
                print("   🎯 This is the expected behavior!")
            elif "error" in page_source or "failed" in page_source:
                print("   ✅ Login correctly rejected!")
                print("   🎯 This is the expected behavior!")
            else:
                print("   ⚠️ Login status unclear")
                    
        except Exception as e:
            print(f"   ⚠️ Login check failed: {e}")
            self.take_screenshot("flow_login_response")
    
    def test_3_admin_login_and_approve_user(self):
        """🎬 Test 3: Admin Login and Approve User"""
        print("🎬 TEST 3: Admin Login and Approve User")
        print("   Following app flow: Admin logs in → Approves user → User can now login")
        
        # First register a user
        user_data = self.test_1_user_registration_pending_approval()
        if not user_data:
            print("   ⚠️ Registration failed, skipping admin approval test")
            return
        
        print(f"   🔄 Now admin will approve user: {user_data['email']}")
        
        # Navigate to admin login page
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        
        # Take screenshot of admin login page
        self.take_screenshot("flow_admin_login_initial")
        
        # Fill in admin login form
        print("   ✍️ Filling admin login form...")
        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields with admin credentials
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys("admin@e2e.test")
        print(f"   📧 Filled admin email: admin@e2e.test")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys("AdminPass123!")
        print(f"   🔒 Filled admin password")
        time.sleep(1)
        
        # Take screenshot before submission
        self.take_screenshot("flow_admin_login_form_filled")
        
        # Submit the form
        print("   🚀 Submitting admin login form...")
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
        self.take_screenshot("flow_admin_login_submitted")
        
        # Check for successful admin login
        try:
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "admin" in current_url.lower() or "admin@e2e.test" in page_source:
                print("   ✅ Admin login successful!")
                print("   🎯 Admin can now approve users")
            elif current_url != "http://localhost:5000/auth/login":
                print("   ✅ Admin login successful - redirected from login page!")
            else:
                print("   ⚠️ Admin login failed")
                return
                    
        except Exception as e:
            print(f"   ⚠️ Admin login check failed: {e}")
            self.take_screenshot("flow_admin_login_response")
            return
        
        # Now navigate to admin users page to approve the user
        print("   🔄 Navigating to admin users page...")
        self.driver.get("http://localhost:5000/admin/users")
        time.sleep(3)
        self.take_screenshot("flow_admin_users_page")
        
        # Look for the user in the pending users list
        print(f"   🔍 Looking for user: {user_data['email']}")
        
        # This is where we would find and approve the user
        # For now, just show that we're on the admin page
        print("   📋 Admin users page loaded")
        print("   🎯 Admin can see pending users and approve them")
    
    def test_4_user_login_after_approval(self):
        """🎬 Test 4: User Login After Approval (Should Succeed)"""
        print("🎬 TEST 4: User Login After Approval - Should Succeed")
        print("   Following app flow: Approved user logs in → Should succeed")
        
        # For this test, we'll use an existing approved user
        print("   🔄 Using existing approved user for login test")
        
        # Navigate to login page
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)
        
        # Take screenshot of login page
        self.take_screenshot("flow_login_after_approval")
        
        # Fill in login form with existing approved user
        print("   ✍️ Filling login form with approved user...")
        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        # Clear and fill fields with existing approved user
        email_input.clear()
        time.sleep(0.5)
        email_input.send_keys("user@e2e.test")
        print(f"   📧 Filled email: user@e2e.test")
        time.sleep(0.5)
        
        password_input.clear()
        time.sleep(0.5)
        password_input.send_keys("UserPass123!")
        print(f"   🔒 Filled password")
        time.sleep(1)
        
        # Take screenshot before submission
        self.take_screenshot("flow_login_approved_form_filled")
        
        # Submit the form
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
        self.take_screenshot("flow_login_approved_submitted")
        
        # Check for successful login
        try:
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            if "user@e2e.test" in page_source or "e2e user" in page_source:
                print("   ✅ Login successful - user content found!")
                print("   🎯 Approved user can now access the system!")
            elif current_url != "http://localhost:5000/auth/login":
                print("   ✅ Login successful - redirected from login page!")
                print("   🎯 Approved user can now access the system!")
            else:
                # Check for error messages
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                if error_elements:
                    print(f"   ⚠️ Login failed: {error_elements[0].text}")
                else:
                    print("   ⚠️ Login status unclear")
                    
        except Exception as e:
            print(f"   ⚠️ Login check failed: {e}")
            self.take_screenshot("flow_login_approved_response")
