"""
E2E Tests for Feedback Submission Workflows
Tests real user interactions with feedback forms
"""
import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os


class TestFeedbackWorkflows:
    """Test feedback submission workflows in the browser"""
    
    def test_feedback_submission_workflow(self, driver, live_server, screenshot_dir):
        """Test complete feedback submission workflow in browser"""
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
        
        # Navigate to feedback submission page
        driver.get("http://localhost:5000/feedback/submit")
        
        # Take screenshot of feedback page
        take_screenshot(driver, "feedback_page", screenshot_dir)
        
        # Verify we're on the feedback page
        assert "Feedback" in driver.title or "Submit" in driver.title
        
        # Fill in feedback form
        text_area = driver.find_element(By.NAME, "text")
        rating_select = driver.find_element(By.NAME, "rating")
        
        # Clear and fill text area
        text_area.clear()
        text_area.send_keys("This is a comprehensive feedback submission for E2E testing. The application works well and I'm very satisfied with the user experience.")
        
        # Select rating
        select = Select(rating_select)
        select.select_by_value("5")
        
        # Take screenshot before submission
        take_screenshot(driver, "feedback_form_filled", screenshot_dir)
        
        # Submit the form
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for response and take screenshot
        time.sleep(3)
        take_screenshot(driver, "feedback_submitted", screenshot_dir)
        
        # Check for success message
        try:
            success_message = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "alert-success"))
            )
            assert "feedback" in success_message.text.lower()
        except TimeoutException:
            # Check if we got redirected to dashboard
            assert "Dashboard" in driver.title or "Home" in driver.title
    
    def test_feedback_validation_errors(self, driver, live_server, screenshot_dir):
        """Test feedback form validation in browser"""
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
        
        # Navigate to feedback submission page
        driver.get("http://localhost:5000/feedback/submit")
        
        # Test empty form submission
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        time.sleep(1)
        take_screenshot(driver, "feedback_empty_validation", screenshot_dir)
        
        # Check for validation errors
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show validation errors for empty form"
        
        # Test short feedback text
        text_area = driver.find_element(By.NAME, "text")
        text_area.clear()
        text_area.send_keys("Too short")
        
        submit_button.click()
        time.sleep(1)
        take_screenshot(driver, "feedback_short_text", screenshot_dir)
        
        # Check for text validation error
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show text validation error"
        
        # Test without rating
        text_area.clear()
        text_area.send_keys("This is a valid feedback text that meets the minimum length requirement.")
        
        # Clear rating selection
        rating_select = driver.find_element(By.NAME, "rating")
        select = Select(rating_select)
        select.select_by_index(0)  # Select first option (usually empty)
        
        submit_button.click()
        time.sleep(1)
        take_screenshot(driver, "feedback_no_rating", screenshot_dir)
        
        # Check for rating validation error
        error_elements = driver.find_elements(By.CLASS_NAME, "invalid-feedback")
        assert len(error_elements) > 0, "Should show rating validation error"
    
    def test_feedback_without_authentication(self, driver, live_server, screenshot_dir):
        """Test feedback submission without authentication"""
        # Navigate to feedback submission page without logging in
        driver.get("http://localhost:5000/feedback/submit")
        
        # Take screenshot
        take_screenshot(driver, "feedback_unauthorized", screenshot_dir)
        
        # Should be redirected to login page
        assert "Login" in driver.title or "Sign In" in driver.title
    
    def test_feedback_form_elements(self, driver, live_server, screenshot_dir):
        """Test that feedback form has all required elements"""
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
        
        # Navigate to feedback submission page
        driver.get("http://localhost:5000/feedback/submit")
        
        # Take screenshot
        take_screenshot(driver, "feedback_form_elements", screenshot_dir)
        
        # Check for required form elements
        assert driver.find_element(By.NAME, "text"), "Text area should be present"
        assert driver.find_element(By.NAME, "rating"), "Rating select should be present"
        assert driver.find_element(By.CSS_SELECTOR, "button[type='submit']"), "Submit button should be present"
        
        # Check for rating options (1-5)
        rating_select = driver.find_element(By.NAME, "rating")
        select = Select(rating_select)
        options = select.options
        
        # Should have rating options from 1 to 5
        rating_values = [option.get_attribute("value") for option in options if option.get_attribute("value")]
        assert "1" in rating_values, "Rating 1 should be available"
        assert "5" in rating_values, "Rating 5 should be available"
        assert len(rating_values) >= 5, "Should have at least 5 rating options"


def take_screenshot(driver, name, screenshot_dir):
    """Helper function to take screenshots"""
    import time
    timestamp = int(time.time())
    filename = f"{name}_{timestamp}.png"
    filepath = os.path.join(screenshot_dir, filename)
    driver.save_screenshot(filepath)
    return filepath
