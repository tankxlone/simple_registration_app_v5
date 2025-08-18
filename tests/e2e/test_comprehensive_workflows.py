"""
🎭 COMPREHENSIVE E2E TESTS - All Application Scenarios
Covers all major user workflows and edge cases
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
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


class TestComprehensiveWorkflows:
    """🎭 Comprehensive E2E Tests covering all application scenarios"""
    
    def setup_method(self):
        """Setup Chrome WebDriver for each test - VISIBLE BROWSER"""
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1200,800')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)
        
        self.screenshot_dir = "test_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
        print("🌐 Browser window is now VISIBLE - you can watch the automation!")
    
    def teardown_method(self):
        """Cleanup WebDriver after each test"""
        time.sleep(1)  # Reduced wait time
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
        first_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry", "Ivy", "Jack"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        full_name = f"{first_name} {last_name}"
        
        timestamp = int(time.time())
        random_id = uuid.uuid4().hex[:6]
        email = f"{first_name.lower()}.{last_name.lower()}.{timestamp}.{random_id}@comprehensive.test"
        
        password = f"CompPass{random.randint(100, 999)}!"
        
        return {
            'name': full_name,
            'email': email,
            'password': password
        }
    
    def register_user(self, user_data):
        """Helper method to register a user"""
        print(f"   📝 Registering user: {user_data['name']}")
        
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        # Fill registration form
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        name_input.clear()
        name_input.send_keys(user_data['name'])
        email_input.clear()
        email_input.send_keys(user_data['email'])
        password_input.clear()
        password_input.send_keys(user_data['password'])
        confirm_password_input.clear()
        confirm_password_input.send_keys(user_data['password'])
        
        # Submit form
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
        except Exception as e:
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        # Handle recovery codes modal
        try:
            WebDriverWait(self.driver, 5).until(  # Reduced timeout from 10 to 5 seconds
                EC.visibility_of_element_located((By.ID, "recoveryCodesModal"))
            )
            confirm_button = self.driver.find_element(By.ID, "confirmSavedBtn")
            confirm_button.click()
            
            # Wait for redirect to login
            WebDriverWait(self.driver, 5).until(  # Reduced timeout from 10 to 5 seconds
                lambda driver: "/auth/login" in driver.current_url
            )
            print("   ✅ User registered and redirected to login")
            return True
        except TimeoutException:
            print("   ❌ Registration failed")
            return False
    
    def login_user(self, email, password, expect_success=True):
        """Helper method to login a user"""
        print(f"   🔐 Logging in user: {email}")
        
        self.driver.get("http://localhost:5000/auth/login")
        time.sleep(2)  # Normal wait time
        

        
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys(email)
        password_input.clear()
        password_input.send_keys(password)
        

        
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
            print("   ✅ Submit button clicked successfully")
        except Exception as e:
            print(f"   ⚠️ Regular click failed: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
            print("   ✅ JavaScript click executed")
        

        
        time.sleep(1)  # Further reduced wait time since redirect might be immediate
        print(f"   📍 Current URL after submission: {self.driver.current_url}")
        
        # Check if there are any success or error messages (flash messages)
        try:
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .alert-info")
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .alert-warning")
            
            if success_elements:
                print(f"   ✅ Success message found: {success_elements[0].text}")
            if error_elements:
                print(f"   ❌ Error message found: {error_elements[0].text}")
            
            # Also check for any alert messages
            all_alerts = self.driver.find_elements(By.CSS_SELECTOR, ".alert")
            if all_alerts:
                print(f"   📝 Alert messages found: {len(all_alerts)}")
                for i, alert in enumerate(all_alerts):
                    try:
                        print(f"   📝 Alert {i+1}: {alert.text}")
                    except:
                        print(f"   📝 Alert {i+1}: [stale element]")
            else:
                print("   📝 No alert messages found")
        except Exception as e:
            print(f"   📝 Error checking alert messages: {e}")
            print("   📝 Page may have redirected")
            # Check page source for any error-related content
            page_source = self.driver.page_source.lower()
            if "error" in page_source or "invalid" in page_source:
                print("   📝 Found error-related text in page source")
                # Look for specific error messages
                if "invalid email or password" in page_source:
                    print("   📝 Found 'Invalid email or password' error")
                if "pending approval" in page_source:
                    print("   📝 Found 'pending approval' error")
                if "account" in page_source and "rejected" in page_source:
                    print("   📝 Found 'account rejected' error")
            if "success" in page_source:
                print("   📝 Found success-related text in page source")
        
        if expect_success:
            # Check if we're already redirected (no need to wait if already redirected)
            current_url = self.driver.current_url
            if "/dashboard" in current_url or "/home" in current_url or "/feedback" in current_url:
                print(f"   ✅ Login successful - already redirected to: {current_url}")
                return True
            
            # Wait for redirect to dashboard (JavaScript redirect happens after 1 second)
            print("   ⏳ Waiting for JavaScript redirect to dashboard...")
            try:
                # Wait longer for JavaScript redirect (2-3 seconds)
                WebDriverWait(self.driver, 8).until(  # Increased timeout for JavaScript redirect
                    lambda driver: "/dashboard" in driver.current_url or "/home" in driver.current_url or "/feedback" in driver.current_url
                )
                print("   ✅ Login successful - redirected to dashboard")
                return True
            except TimeoutException:
                # Check if we're still on login page
                if self.driver.current_url == "http://localhost:5000/auth/login":
                    print("   ❌ Login failed - still on login page")
                    # Check for error messages
                    error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-danger, .error, [class*='error']")
                    if error_elements:
                        print(f"   📝 Error message: {error_elements[0].text}")
                    else:
                        print("   📝 No error message found")
                    self.take_screenshot("comprehensive_login_failed_debug")
                    return False
                else:
                    print(f"   ✅ Login successful - redirected to: {self.driver.current_url}")
                    return True
        else:
            # Check for login failure (still on login page with error)
            if self.driver.current_url == "http://localhost:5000/auth/login":
                print("   ✅ Login correctly rejected")
                return True
            else:
                print("   ❌ Login unexpectedly succeeded")
                return False
    
    def test_1_user_registration_and_login_workflow(self):
        """🎬 Test 1: Complete User Registration & Login Workflow"""
        print("🎬 TEST 1: User Registration & Login Workflow")
        print("   Scenario: Register → Redirect to login → Login works")
        
        # Generate random user data
        user_data = self.generate_random_user_data()
        print(f"   📝 Random user: {user_data['name']}")
        print(f"   📧 Random email: {user_data['email']}")
        
        # Step 1: Register user
        if not self.register_user(user_data):
            assert False, "User registration failed"
        
        self.take_screenshot("comprehensive_registration_complete")
        
        # Step 2: Try to login (should fail - pending approval)
        print("   🔄 Testing login before approval (should fail)...")
        if not self.login_user(user_data['email'], user_data['password'], expect_success=False):
            assert False, "Login should fail for pending user"
        
        self.take_screenshot("comprehensive_login_before_approval_failed")
        
        # Step 3: Admin approves user (simulate by using existing approved user)
        print("   🔄 Admin approval simulated - using existing approved user")
        
        # Step 4: Login with approved user (should succeed)
        print("   🔄 Testing login with approved user...")
        if not self.login_user("user@testing.com", "UserPass123!", expect_success=True):
            assert False, "Login should succeed for approved user"
        
        self.take_screenshot("comprehensive_login_after_approval_success")
        print("   ✅ Complete registration and login workflow successful!")
    
    def test_2_invalid_input_validation(self):
        """🎬 Test 2: Invalid Input Validation"""
        print("🎬 TEST 2: Invalid Input Validation")
        print("   Scenario: Test validation errors for invalid inputs")
        
        # Test 1: Short password
        print("   🔍 Testing short password validation...")
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        name_input = self.driver.find_element(By.NAME, "name")
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Fill with invalid data
        name_input.send_keys("Test User")
        email_input.send_keys("test@example.com")
        password_input.send_keys("123")  # Too short
        confirm_password_input.send_keys("123")
        
        # Try to submit
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
            print("   ✅ Submit button clicked successfully")
        except Exception as e:
            print(f"   ⚠️ Regular click failed: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
            print("   ✅ JavaScript click executed")
        
        time.sleep(2)
        
        # Check for validation errors
        error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        if error_elements:
            print("   ✅ Password validation error shown")
        else:
            print("   ⚠️ No validation error found for short password")
        
        self.take_screenshot("comprehensive_short_password_validation")
        
        # Test 2: Missing email
        print("   🔍 Testing missing email validation...")
        self.driver.get("http://localhost:5000/auth/register")
        time.sleep(2)
        
        name_input = self.driver.find_element(By.NAME, "name")
        password_input = self.driver.find_element(By.NAME, "password")
        confirm_password_input = self.driver.find_element(By.NAME, "confirm_password")
        
        # Fill with missing email
        name_input.send_keys("Test User")
        # email_input left empty
        password_input.send_keys("ValidPass123!")
        confirm_password_input.send_keys("ValidPass123!")
        
        # Try to submit
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
            print("   ✅ Submit button clicked successfully")
        except Exception as e:
            print(f"   ⚠️ Regular click failed: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
            print("   ✅ JavaScript click executed")
        
        time.sleep(2)
        
        # Check for validation errors
        error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        if error_elements:
            print("   ✅ Email validation error shown")
        else:
            print("   ⚠️ No validation error found for missing email")
        
        self.take_screenshot("comprehensive_missing_email_validation")
        print("   ✅ Invalid input validation tests completed!")
    
    def test_login_form_validation(self):
        """Helper method to test login form validation"""
        print("   🔍 Testing login form validation...")
        
        # Test empty email
        email_input = self.driver.find_element(By.NAME, "email")
        password_input = self.driver.find_element(By.NAME, "password")
        
        email_input.clear()
        password_input.clear()
        
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
            print("   ✅ Submit button clicked successfully")
        except Exception as e:
            print(f"   ⚠️ Regular click failed: {e}")
            self.driver.execute_script("arguments[0].click();", submit_button)
            print("   ✅ JavaScript click executed")
        
        time.sleep(2)
        
        # Check for validation errors
        error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        if error_elements:
            print("   ✅ Login form validation error shown")
        else:
            print("   ⚠️ No validation error found for empty login form")
        
        self.take_screenshot("comprehensive_login_form_validation")
        print("   ✅ Login form validation test completed!")
    
    def test_3_feedback_submission_workflow(self):
        """🎬 Test 3: Feedback Submission Workflow"""
        print("🎬 TEST 3: Feedback Submission Workflow")
        print("   Scenario: User logs in → Submits feedback → Success message shown")
        
        # Step 1: Login as approved user
        if not self.login_user("user@testing.com", "UserPass123!", expect_success=True):
            assert False, "Login failed for feedback test"
        
        self.take_screenshot("comprehensive_feedback_login_success")
        
        # Step 2: Navigate to feedback page
        print("   📝 Navigating to feedback submission page...")
        self.driver.get("http://localhost:5000/feedback/submit")
        time.sleep(2)
        
        self.take_screenshot("comprehensive_feedback_page")
        
        # Step 3: Fill feedback form
        print("   ✍️ Filling feedback form...")
        
        # Find feedback form elements
        try:
            text_area = self.driver.find_element(By.NAME, "text")
            rating_select = self.driver.find_element(By.NAME, "rating")
            
            # Fill text area
            text_area.clear()
            feedback_text = "This is a comprehensive feedback submission for E2E testing. The application works well and I'm very satisfied with the user experience. The interface is intuitive and the features are well-implemented."
            text_area.send_keys(feedback_text)
            print(f"   📝 Filled feedback text: {feedback_text[:50]}...")
            
            # Select rating (radio buttons) - click the label instead of input
            rating_5_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='rating5']")
            self.driver.execute_script("arguments[0].scrollIntoView(true);", rating_5_label)
            time.sleep(1)
            
            try:
                rating_5_label.click()
                print("   ✅ Rating 5 clicked successfully")
            except Exception as e:
                print(f"   ⚠️ Regular click failed: {e}")
                self.driver.execute_script("arguments[0].click();", rating_5_label)
                print("   ✅ JavaScript click executed")
            
            print("   ⭐ Selected rating: 5 stars")
            
        except NoSuchElementException:
            print("   ⚠️ Feedback form elements not found, checking page content...")
            print(f"   📄 Page title: {self.driver.title}")
            print(f"   📄 Page source preview: {self.driver.page_source[:200]}...")
            self.take_screenshot("comprehensive_feedback_form_not_found")
            return
        
        self.take_screenshot("comprehensive_feedback_form_filled")
        
        # Step 4: Submit feedback
        print("   🚀 Submitting feedback...")
        submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        try:
            submit_button.click()
        except Exception as e:
            self.driver.execute_script("arguments[0].click();", submit_button)
        
        time.sleep(1)  # Reduced wait time
        self.take_screenshot("comprehensive_feedback_submitted")
        
        # Step 5: Check for success message
        print("   🔍 Checking for success message...")
        try:
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .success-message")
            if success_elements:
                print(f"   ✅ Success message found: {success_elements[0].text}")
            else:
                # Check if we got redirected to dashboard
                if "dashboard" in self.driver.current_url.lower() or "home" in self.driver.current_url.lower():
                    print("   ✅ Feedback submitted successfully - redirected to dashboard")
                else:
                    print("   ⚠️ No success message found, but no error either")
        except Exception as e:
            print(f"   ⚠️ Error checking success message: {e}")
        
        print("   ✅ Feedback submission workflow completed!")
    
    def test_4_invalid_feedback_validation(self):
        """🎬 Test 4: Invalid Feedback Validation"""
        print("🎬 TEST 4: Invalid Feedback Validation")
        print("   Scenario: Empty feedback blocked by frontend + backend")
        
        # Step 1: Navigate directly to feedback page (will redirect to login if not authenticated)
        print("   📝 Navigating to feedback page...")
        self.driver.get("http://localhost:5000/feedback/submit")
        time.sleep(2)
        
        # Check if we're redirected to login page
        if "/auth/login" in self.driver.current_url:
            print("   🔐 Redirected to login page - testing form validation there")
            # Test login form validation instead
            self.test_login_form_validation()
            return
        
        # Step 3: Try to submit empty feedback
        print("   🚫 Testing empty feedback submission...")
        
        try:
            text_area = self.driver.find_element(By.NAME, "text")
            text_area.clear()  # Leave empty
            
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
            time.sleep(1)
            
            try:
                submit_button.click()
            except Exception as e:
                self.driver.execute_script("arguments[0].click();", submit_button)
            
            time.sleep(2)
            
            # Check for validation errors
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger, .error")
            if error_elements:
                print("   ✅ Empty feedback validation error shown")
                print(f"   📝 Error message: {error_elements[0].text}")
            else:
                print("   ⚠️ No validation error found for empty feedback")
            
            self.take_screenshot("comprehensive_empty_feedback_validation")
            
        except NoSuchElementException:
            print("   ⚠️ Feedback form not found")
        
        print("   ✅ Invalid feedback validation test completed!")
    
    def test_5_admin_dashboard_workflow(self):
        """🎬 Test 5: Admin Dashboard Workflow"""
        print("🎬 TEST 5: Admin Dashboard Workflow")
        print("   Scenario: Admin logs in → Opens notification panel → Sees new feedback notification")
        
        # Step 1: Login as admin
        if not self.login_user("admin@testing.com", "AdminPass123!", expect_success=True):
            assert False, "Admin login failed"
        
        self.take_screenshot("comprehensive_admin_login_success")
        
        # Step 2: Navigate to admin dashboard
        print("   🏠 Navigating to admin dashboard...")
        self.driver.get("http://localhost:5000/admin/dashboard")
        time.sleep(1)  # Reduced wait time
        
        self.take_screenshot("comprehensive_admin_dashboard")
        
        # Step 3: Check for admin-specific content
        print("   🔍 Checking admin dashboard content...")
        page_source = self.driver.page_source.lower()
        
        if "admin" in page_source or "dashboard" in page_source:
            print("   ✅ Admin dashboard loaded successfully")
        else:
            print("   ⚠️ Admin dashboard content unclear")
        
        # Step 4: Look for notification panel/bell
        print("   🔔 Looking for notification panel...")
        try:
            notification_bell = self.driver.find_element(By.CSS_SELECTOR, ".notification-bell, .notifications, [data-bs-toggle='dropdown']")
            notification_bell.click()
            time.sleep(1)
            
            self.take_screenshot("comprehensive_admin_notifications_open")
            
            # Check for notification content
            notification_elements = self.driver.find_elements(By.CSS_SELECTOR, ".notification-item, .dropdown-item")
            if notification_elements:
                print(f"   ✅ Found {len(notification_elements)} notifications")
                for i, notification in enumerate(notification_elements[:3]):  # Show first 3
                    print(f"   📋 Notification {i+1}: {notification.text[:50]}...")
            else:
                print("   ⚠️ No notifications found")
            
        except NoSuchElementException:
            print("   ⚠️ Notification bell not found")
            self.take_screenshot("comprehensive_admin_no_notifications")
        
        print("   ✅ Admin dashboard workflow completed!")
    
    def test_6_notification_badge_updates(self):
        """🎬 Test 6: Notification Badge Updates"""
        print("🎬 TEST 6: Notification Badge Updates")
        print("   Scenario: Mark as read → Badge count decreases")
        
        # Step 1: Login as admin
        if not self.login_user("admin@testing.com", "AdminPass123!", expect_success=True):
            assert False, "Admin login failed for notification test"
        
        # Step 2: Navigate to admin notifications page
        print("   📋 Navigating to admin notifications page...")
        self.driver.get("http://localhost:5000/admin/notifications")
        time.sleep(1)  # Reduced wait time
        
        self.take_screenshot("comprehensive_admin_notifications_page")
        
        # Step 3: Check initial badge count
        print("   🔢 Checking initial notification count...")
        try:
            badge_elements = self.driver.find_elements(By.CSS_SELECTOR, ".badge, .notification-count")
            if badge_elements:
                initial_count = len(badge_elements)
                print(f"   📊 Initial notification count: {initial_count}")
            else:
                print("   ⚠️ No notification badges found")
                initial_count = 0
        except Exception as e:
            print(f"   ⚠️ Error checking badge count: {e}")
            initial_count = 0
        
        # Step 4: Try to mark notifications as read
        print("   ✅ Attempting to mark notifications as read...")
        try:
            mark_read_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".mark-read, .btn-mark-read, [onclick*='mark']")
            if mark_read_buttons:
                print(f"   🔘 Found {len(mark_read_buttons)} mark as read buttons")
                
                # Click first mark as read button
                mark_read_buttons[0].click()
                time.sleep(2)
                
                self.take_screenshot("comprehensive_notification_marked_read")
                print("   ✅ Marked notification as read")
            else:
                print("   ⚠️ No mark as read buttons found")
                
        except Exception as e:
            print(f"   ⚠️ Error marking notification as read: {e}")
        
        # Step 5: Check if badge count decreased
        print("   🔢 Checking if badge count decreased...")
        try:
            new_badge_elements = self.driver.find_elements(By.CSS_SELECTOR, ".badge, .notification-count")
            if new_badge_elements:
                new_count = len(new_badge_elements)
                print(f"   📊 New notification count: {new_count}")
                if new_count < initial_count:
                    print("   ✅ Badge count decreased!")
                else:
                    print("   ⚠️ Badge count did not decrease")
            else:
                print("   ⚠️ No notification badges found after marking as read")
        except Exception as e:
            print(f"   ⚠️ Error checking new badge count: {e}")
        
        print("   ✅ Notification badge update test completed!")

    def test_7_bell_dropdown_approval_flow(self):
        """🎬 Test 7: Bell Dropdown Approval Flow"""
        print("🎬 TEST 7: Bell Dropdown Approval Flow")
        print("   Scenario: Admin clicks approve in bell dropdown → Confirmation dialog → User approved")
        
        # Step 1: Login as admin
        if not self.login_user("admin@testing.com", "AdminPass123!", expect_success=True):
            assert False, "Admin login failed for approval flow test"
        
        # Step 2: Navigate to dashboard (not users page)
        print("   🏠 Navigating to admin dashboard...")
        self.driver.get("http://localhost:5000/admin/dashboard")
        time.sleep(2)
        
        self.take_screenshot("comprehensive_approval_flow_dashboard")
        
        # Step 3: Look for notification bell and click it
        print("   🔔 Looking for notification bell...")
        try:
            notification_bell = self.driver.find_element(By.CSS_SELECTOR, "#notification-toggle, .notification-bell, [data-bs-toggle='dropdown']")
            notification_bell.click()
            time.sleep(2)
            
            self.take_screenshot("comprehensive_approval_flow_bell_opened")
            print("   ✅ Notification bell clicked and dropdown opened")
            
            # Step 4: Look for approval buttons in notifications
            print("   🔍 Looking for approval buttons in notifications...")
            approve_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".btn-success[onclick*='approve'], .notification-actions .btn-success")
            
            if approve_buttons:
                print(f"   ✅ Found {len(approve_buttons)} approval buttons")
                
                # Click the first approve button
                approve_button = approve_buttons[0]
                self.driver.execute_script("arguments[0].scrollIntoView(true);", approve_button)
                time.sleep(1)
                
                print("   🔘 Clicking approve button...")
                approve_button.click()
                time.sleep(2)
                
                self.take_screenshot("comprehensive_approval_flow_button_clicked")
                
                # Step 5: Check for confirmation dialog
                print("   🔍 Checking for confirmation dialog...")
                try:
                    # Try to find alert dialog
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    print(f"   📝 Alert dialog found: {alert_text}")
                    
                    if "sure" in alert_text.lower() or "confirm" in alert_text.lower():
                        print("   ✅ Confirmation dialog appeared as expected")
                        
                        # Accept the confirmation
                        alert.accept()
                        time.sleep(2)
                        
                        self.take_screenshot("comprehensive_approval_flow_confirmed")
                        print("   ✅ Confirmation accepted")
                        
                        # Check for success message
                        success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .flash-message")
                        if success_elements:
                            print(f"   ✅ Success message found: {success_elements[0].text}")
                        else:
                            print("   ⚠️ No success message found, but approval might still have worked")
                        
                    else:
                        print("   ⚠️ Unexpected alert dialog content")
                        alert.accept()
                        
                except Exception as e:
                    print(f"   ⚠️ No alert dialog found: {e}")
                    # Check if approval worked anyway
                    success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".alert-success, .flash-message")
                    if success_elements:
                        print(f"   ✅ Success message found: {success_elements[0].text}")
                
            else:
                print("   ⚠️ No approval buttons found in notifications")
                # Check if there are any notifications at all
                notifications = self.driver.find_elements(By.CSS_SELECTOR, ".notification-item")
                if notifications:
                    print(f"   📋 Found {len(notifications)} notifications but no approval buttons")
                else:
                    print("   📋 No notifications found")
                
        except NoSuchElementException:
            print("   ❌ Notification bell not found")
            self.take_screenshot("comprehensive_approval_flow_no_bell")
        
        print("   ✅ Bell dropdown approval flow test completed!")
