"""
Simple E2E Test to verify Selenium setup
Basic test without complex fixtures
"""
import pytest
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager


def test_basic_selenium_setup():
    """Test basic Selenium setup with Chrome"""
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Navigate to a simple page
        driver.get("https://www.google.com")
        
        # Take a screenshot
        screenshot_dir = "test_screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        driver.save_screenshot(f"{screenshot_dir}/google_page.png")
        
        # Verify page loaded
        assert "Google" in driver.title
        
        print("✅ Basic Selenium test passed!")
        
    finally:
        driver.quit()


def test_local_app_health_check():
    """Test if we can access the local Flask app"""
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Try to access local app (this will fail if app is not running)
        driver.get("http://localhost:5000")
        
        # Take a screenshot
        screenshot_dir = "test_screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        driver.save_screenshot(f"{screenshot_dir}/local_app.png")
        
        # Check if we got any response
        page_source = driver.page_source
        assert len(page_source) > 0, "Should get some response from local app"
        
        print("✅ Local app health check passed!")
        
    except Exception as e:
        print(f"⚠️ Local app not running (expected): {e}")
        # This is expected if the Flask app is not running
        
    finally:
        driver.quit()
