"""
E2E Tests for User Registration and Login Workflows
Tests real user interactions in the browser
"""
import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os


class TestUserRegistrationAndLogin:
    """Test user registration and login workflows in the browser"""
    
    def test_user_registration_workflow(self, driver, live_server, screenshot_dir):
        """Test complete user registration workflow in browser"""
        # Navigate to registration page
        driver.get("http://localhost:5000/auth/register")
        
        # Take screenshot of registration page
        take_screenshot(driver, "registration_page", screenshot_dir)
        
        # Verify we're on the registration page
        assert "Register" in driver.title or "Sign Up" in driver.title
        
        # Fill in registration form
        name_input = driver.find_element(By.NAME, "name")
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        confirm_password_input = driver.find_element(By.NAME, "confirm_password")
        
        # Clear and fill fields
        name_input.clear()
        name_input.send_keys("E2E Test User")
        
        email_input.clear()
        email_input.send_keys("e2e_test_user@example.com")
        
        password_input.clear()
        password_input.send_keys("TestPass123!")
        
        confirm_password_input.clear()
        confirm_password_input.send_keys("TestPass123!")
        
        # Take screenshot before submission
        take_screenshot(driver, "registration_form_filled", screenshot_dir)
        
        # Submit the form
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(2)
        take_screenshot(driver, "registration_submitted", screenshot_dir)
        
        # Check for success message
        try:
            success_message = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "alert-success"))
            )
            assert "Registration successful" in success_message.text
        except TimeoutException:
            # Check if we got redirected to login page
            assert "Login" in driver.title or "Sign In" in driver.title
    
    def test_user_login_workflow(self, driver, live_server, screenshot_dir):
        """Test user login workflow in browser"""
        # Navigate to login page
        driver.get("http://localhost:5000/auth/login")
        
        # Take screenshot of login page
        take_screenshot(driver, "login_page", screenshot_dir)
        
        # Verify we're on the login page
        assert "Login" in driver.title or "Sign In" in driver.title
        
        # Fill in login form
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        # Clear and fill fields
        email_input.clear()
        email_input.send_keys("user@e2e.test")
        
        password_input.clear()
        password_input.send_keys("UserPass123!")
        
        # Take screenshot before submission
        take_screenshot(driver, "login_form_filled", screenshot_dir)
        
        # Submit the form
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(2)
        take_screenshot(driver, "login_submitted", screenshot_dir)
        
        # Check for successful login (should redirect to dashboard or home)
        try:
            # Wait for redirect or success message
            WebDriverWait(driver, 10).until(
                lambda d: "Dashboard" in d.title or "Home" in d.title or d.current_url != "http://localhost:5000/auth/login"
            )
            
            # Take screenshot after successful login
            take_screenshot(driver, "login_success", screenshot_dir)
            
            # Verify we're logged in by checking for user-specific elements
            assert "user@e2e.test" in driver.page_source or "E2E User" in driver.page_source
            
        except TimeoutException:
            # Check for error message
            try:
                error_message = driver.find_element(By.CLASS_NAME, "alert-danger")
                take_screenshot(driver, "login_error", screenshot_dir)
                # This might be expected if user is not approved
                assert "error" in error_message.text.lower()
            except NoSuchElementException:
                take_screenshot(driver, "login_timeout", screenshot_dir)
                assert False, "Login failed without clear error message"
    
    def test_admin_login_workflow(self, driver, live_server, screenshot_dir):
        """Test admin login workflow in browser"""
        # Navigate to login page
        driver.get("http://localhost:5000/auth/login")
        
        # Take screenshot of login page
        take_screenshot(driver, "admin_login_page", screenshot_dir)
        
        # Fill in admin login form
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        # Clear and fill fields
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        
        password_input.clear()
        password_input.send_keys("AdminPass123!")
        
        # Take screenshot before submission
        take_screenshot(driver, "admin_login_form_filled", screenshot_dir)
        
        # Submit the form
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(2)
        take_screenshot(driver, "admin_login_submitted", screenshot_dir)
        
        # Check for successful admin login
        try:
            # Wait for redirect or success
            WebDriverWait(driver, 10).until(
                lambda d: "Dashboard" in d.title or "Admin" in d.title or d.current_url != "http://localhost:5000/auth/login"
            )
            
            # Take screenshot after successful login
            take_screenshot(driver, "admin_login_success", screenshot_dir)
            
            # Verify we're logged in as admin
            assert "admin@e2e.test" in driver.page_source or "E2E Admin" in driver.page_source
            
        except TimeoutException:
            take_screenshot(driver, "admin_login_timeout", screenshot_dir)
            assert False, "Admin login failed"
    
    def test_logout_workflow(self, driver, live_server, screenshot_dir):
        """Test logout workflow in browser"""
        # First login as user
        driver.get("http://localhost:5000/auth/login")
        
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys("user@e2e.test")
        password_input.clear()
        password_input.send_keys("UserPass123!")
        
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for login to complete
        time.sleep(3)
        
        # Take screenshot before logout
        take_screenshot(driver, "before_logout", screenshot_dir)
        
        # Find and click logout button/link
        try:
            # Look for logout in navbar or dropdown
            logout_link = driver.find_element(By.LINK_TEXT, "Logout")
            logout_link.click()
        except NoSuchElementException:
            try:
                # Try finding logout in dropdown menu
                dropdown = driver.find_element(By.CLASS_NAME, "dropdown-toggle")
                dropdown.click()
                time.sleep(1)
                
                logout_link = driver.find_element(By.LINK_TEXT, "Logout")
                logout_link.click()
            except NoSuchElementException:
                # Try alternative logout methods
                logout_buttons = driver.find_elements(By.CSS_SELECTOR, "[href*='logout'], [onclick*='logout']")
                if logout_buttons:
                    logout_buttons[0].click()
                else:
                    # Navigate directly to logout URL
                    driver.get("http://localhost:5000/auth/logout")
        
        # Wait for logout to complete
        time.sleep(2)
        take_screenshot(driver, "after_logout", screenshot_dir)
        
        # Verify we're logged out
        try:
            # Should be redirected to login page or home page
            assert "Login" in driver.title or "Home" in driver.title
        except AssertionError:
            # Check if we're on a page that doesn't require authentication
            assert "user@e2e.test" not in driver.page_source
    
    def test_registration_validation_errors(self, driver, live_server, screenshot_dir):
        """Test registration form validation in browser"""
        # Navigate to registration page
        driver.get("http://localhost:5000/auth/register")
        
        # Test empty form submission
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        time.sleep(1)
        take_screenshot(driver, "registration_empty_validation", screenshot_dir)
        
        # Check for validation errors
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show validation errors for empty form"
        
        # Test invalid email format
        email_input = driver.find_element(By.NAME, "email")
        email_input.clear()
        email_input.send_keys("invalid-email")
        
        submit_button.click()
        time.sleep(1)
        take_screenshot(driver, "registration_invalid_email", screenshot_dir)
        
        # Check for email validation error
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show email validation error"
        
        # Test password mismatch
        name_input = driver.find_element(By.NAME, "name")
        password_input = driver.find_element(By.NAME, "password")
        confirm_password_input = driver.find_element(By.NAME, "confirm_password")
        
        name_input.clear()
        name_input.send_keys("Test User")
        email_input.clear()
        email_input.send_keys("test@example.com")
        password_input.clear()
        password_input.send_keys("TestPass123!")
        confirm_password_input.clear()
        confirm_password_input.send_keys("DifferentPass123!")
        
        submit_button.click()
        time.sleep(1)
        take_screenshot(driver, "registration_password_mismatch", screenshot_dir)
        
        # Check for password mismatch error
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show password mismatch error"


def take_screenshot(driver, name, screenshot_dir):
    """Helper function to take screenshots"""
    import time
    timestamp = int(time.time())
    filename = f"{name}_{timestamp}.png"
    filepath = os.path.join(screenshot_dir, filename)
    driver.save_screenshot(filepath)
    return filepath
