"""
E2E Tests for Admin Dashboard Workflows
Tests admin user management and notification handling in the browser
"""
import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os


class TestAdminWorkflows:
    """Test admin dashboard workflows in the browser"""
    
    def test_admin_dashboard_access(self, driver, live_server, screenshot_dir):
        """Test admin dashboard access and navigation"""
        # First login as admin
        driver.get("http://localhost:5000/auth/login")
        
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        password_input.clear()
        password_input.send_keys("AdminPass123!")
        
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for login to complete
        time.sleep(3)
        
        # Navigate to admin dashboard
        driver.get("http://localhost:5000/admin/dashboard")
        
        # Take screenshot of admin dashboard
        take_screenshot(driver, "admin_dashboard", screenshot_dir)
        
        # Verify we're on the admin dashboard
        assert "Admin" in driver.title or "Dashboard" in driver.title
        
        # Check for admin-specific elements
        assert "admin@e2e.test" in driver.page_source or "E2E Admin" in driver.page_source
        
        # Look for admin navigation elements
        admin_elements = driver.find_elements(By.CSS_SELECTOR, "[href*='admin'], .admin-section")
        assert len(admin_elements) > 0, "Should have admin navigation elements"
    
    def test_admin_user_management(self, driver, live_server, screenshot_dir):
        """Test admin user management functionality"""
        # First login as admin
        driver.get("http://localhost:5000/auth/login")
        
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        password_input.clear()
        password_input.send_keys("AdminPass123!")
        
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for login to complete
        time.sleep(3)
        
        # Navigate to admin users page
        driver.get("http://localhost:5000/admin/users")
        
        # Take screenshot of users page
        take_screenshot(driver, "admin_users_page", screenshot_dir)
        
        # Verify we're on the users management page
        assert "Users" in driver.title or "Manage" in driver.title
        
        # Look for user management elements
        try:
            # Look for user table or list
            user_elements = driver.find_elements(By.CSS_SELECTOR, "table, .user-list, .user-item")
            assert len(user_elements) > 0, "Should have user management interface"
        except NoSuchElementException:
            # Alternative: check for user-related content
            assert "user" in driver.page_source.lower()
    
    def test_admin_notifications(self, driver, live_server, screenshot_dir):
        """Test admin notification management"""
        # First login as admin
        driver.get("http://localhost:5000/auth/login")
        
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        password_input.clear()
        password_input.send_keys("AdminPass123!")
        
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for login to complete
        time.sleep(3)
        
        # Navigate to admin notifications page
        driver.get("http://localhost:5000/admin/notifications")
        
        # Take screenshot of notifications page
        take_screenshot(driver, "admin_notifications_page", screenshot_dir)
        
        # Verify we're on the notifications page
        assert "Notifications" in driver.title or "Admin" in driver.title
        
        # Look for notification elements
        try:
            # Look for notification list or table
            notification_elements = driver.find_elements(By.CSS_SELECTOR, ".notification, .alert, table")
            assert len(notification_elements) > 0, "Should have notification interface"
        except NoSuchElementException:
            # Alternative: check for notification-related content
            assert "notification" in driver.page_source.lower()
    
    def test_admin_access_control(self, driver, live_server, screenshot_dir):
        """Test that regular users cannot access admin pages"""
        # First login as regular user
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
        
        # Try to access admin dashboard
        driver.get("http://localhost:5000/admin/dashboard")
        
        # Take screenshot
        take_screenshot(driver, "user_admin_access_denied", screenshot_dir)
        
        # Should be denied access (403 error or redirected)
        try:
            # Check for error message
            error_elements = driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, h1")
            for element in error_elements:
                if "403" in element.text or "Forbidden" in element.text or "Access Denied" in element.text:
                    assert True
                    return
        except NoSuchElementException:
            pass
        
        # Alternative: check if we're redirected away from admin pages
        current_url = driver.current_url
        assert "admin" not in current_url.lower(), "Regular user should not be able to access admin pages"
    
    def test_admin_navigation(self, driver, live_server, screenshot_dir):
        """Test admin navigation between different admin pages"""
        # First login as admin
        driver.get("http://localhost:5000/auth/login")
        
        email_input = driver.find_element(By.NAME, "email")
        password_input = driver.find_element(By.NAME, "password")
        
        email_input.clear()
        email_input.send_keys("admin@e2e.test")
        password_input.clear()
        email_input.send_keys("AdminPass123!")
        
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        submit_button.click()
        
        # Wait for login to complete
        time.sleep(3)
        
        # Take screenshot of initial page
        take_screenshot(driver, "admin_initial_page", screenshot_dir)
        
        # Test navigation to different admin pages
        admin_pages = [
            "/admin/dashboard",
            "/admin/users", 
            "/admin/notifications"
        ]
        
        for page in admin_pages:
            driver.get(f"http://localhost:5000{page}")
            time.sleep(2)
            
            # Take screenshot
            page_name = page.replace("/", "_").replace("admin_", "")
            take_screenshot(driver, f"admin_{page_name}", screenshot_dir)
            
            # Verify page loaded successfully
            assert driver.current_url.endswith(page), f"Should be on {page}"
            
            # Check for admin-specific content
            assert "admin" in driver.page_source.lower() or "Admin" in driver.title


def take_screenshot(driver, name, screenshot_dir):
    """Helper function to take screenshots"""
    import time
    timestamp = int(time.time())
    filename = f"{name}_{timestamp}.png"
    filepath = os.path.join(screenshot_dir, filename)
    driver.save_screenshot(filepath)
    return filepath
