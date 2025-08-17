#!/usr/bin/env python3
"""
Simple Selenium test script
"""
import sys
import os

# Add virtual environment to path
venv_path = os.path.join(os.getcwd(), 'venv', 'lib', 'python3.12', 'site-packages')
sys.path.insert(0, venv_path)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager
    
    print("✅ Selenium imported successfully!")
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Navigate to a simple page
        driver.get("https://www.google.com")
        
        # Verify page loaded
        assert "Google" in driver.title
        print("✅ Basic Selenium test passed!")
        
    finally:
        driver.quit()
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print(f"Python path: {sys.path}")
except Exception as e:
    print(f"❌ Error: {e}")
