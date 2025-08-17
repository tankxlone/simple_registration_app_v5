#!/usr/bin/env python3
"""
E2E Testing Runner Script
Choose between headless (fast) and visible (real-time) browser testing
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

def print_banner():
    """Print a nice banner"""
    print("=" * 80)
    print("🎭 E2E TESTING SUITE - FLASK APPLICATION")
    print("=" * 80)
    print("Choose your testing mode:")
    print("")

def run_headless_tests():
    """Run E2E tests in headless mode (fast, no visible browser)"""
    print("🚀 Running HEADLESS E2E Tests (Fast Mode)")
    print("   - No visible browser window")
    print("   - Fast execution")
    print("   - Screenshots saved to test_screenshots/")
    print("   - Perfect for CI/CD and automation")
    print("-" * 50)
    
    cmd = [
        "./venv/bin/python3", "-m", "pytest",
        "tests/e2e/test_live_app.py",
        "-v",
        "--tb=short"
    ]
    
    # Set environment variables
    env = os.environ.copy()
    env['PYTHONPATH'] = f"./venv/lib/python3.12/site-packages:{env.get('PYTHONPATH', '')}"
    
    try:
        result = subprocess.run(cmd, check=True, env=env)
        print("\n✅ Headless tests completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Headless tests failed with exit code: {e.returncode}")
        return False

def run_visible_tests():
    """Run E2E tests in visible mode (real-time browser window)"""
    print("🎬 Running VISIBLE E2E Tests (Real-time Mode)")
    print("   - Chrome browser window will open")
    print("   - You can watch automation happening")
    print("   - Slower but impressive to watch")
    print("   - Perfect for debugging and demos")
    print("-" * 50)
    
    cmd = [
        "./venv/bin/python3", "-m", "pytest",
        "tests/e2e/test_visible_demo.py",
        "-v",
        "-s",  # Show print statements
        "--tb=short"
    ]
    
    # Set environment variables
    env = os.environ.copy()
    env['PYTHONPATH'] = f"./venv/lib/python3.12/site-packages:{env.get('PYTHONPATH', '')}"
    
    try:
        result = subprocess.run(cmd, check=True, env=env)
        print("\n✅ Visible tests completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Visible tests failed with exit code: {e.returncode}")
        return False

def run_specific_test(test_name, visible=False):
    """Run a specific test"""
    if "TestProperAppFlow" in test_name:
        test_file = "tests/e2e/test_proper_flow.py"
        visible = True  # Always run proper flow tests in visible mode
    elif "TestComprehensiveWorkflows" in test_name:
        test_file = "tests/e2e/test_comprehensive_workflows.py"
        visible = True  # Always run comprehensive tests in visible mode
    elif visible:
        test_file = "tests/e2e/test_visible_demo.py"
    else:
        test_file = "tests/e2e/test_live_app.py"
    
    print(f"🎯 Running specific test: {test_name}")
    print(f"   Mode: {'Visible' if visible else 'Headless'}")
    print("-" * 50)
    
    cmd = [
        "./venv/bin/python3", "-m", "pytest",
        f"{test_file}::{test_name}",
        "-v",
        "-s" if visible else "",
        "--tb=short"
    ]
    
    # Set environment variables
    env = os.environ.copy()
    env['PYTHONPATH'] = f"./venv/lib/python3.12/site-packages:{env.get('PYTHONPATH', '')}"
    
    try:
        result = subprocess.run(cmd, check=True, env=env)
        print(f"\n✅ Test '{test_name}' completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Test '{test_name}' failed with exit code: {e.returncode}")
        return False

def init_testing_database():
    """Initialize the testing database"""
    print("🧪 Initializing testing database...")
    
    cmd = ["./venv/bin/python3", "init_testing_db.py"]
    
    # Set environment variables
    env = os.environ.copy()
    env['PYTHONPATH'] = f"./venv/lib/python3.12/site-packages:{env.get('PYTHONPATH', '')}"
    
    try:
        result = subprocess.run(cmd, check=True, env=env)
        print("✅ Testing database initialized successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to initialize testing database: {e}")
        return False

def check_flask_app():
    """Check if Flask app is running"""
    import requests
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Flask application is running on http://localhost:5000")
            return True
        else:
            print("⚠️ Flask application responded but not healthy")
            return False
    except requests.exceptions.RequestException:
        print("❌ Flask application is not running on http://localhost:5000")
        print("   Please start the Flask app first:")
        print("   source venv/bin/activate && python run.py")
        return False

def show_test_options():
    """Show available test options"""
    print("\n📋 Available Test Options:")
    print("")
    print("🎭 VISIBLE DEMO TESTS (Real-time browser window):")
    print("   test_1_visible_home_page_demo        - Home page navigation")
    print("   test_2_visible_registration_demo     - Complete registration with random data")
    print("   test_3_visible_login_demo            - Login with registered user")
    print("   test_4_visible_navigation_demo       - Navigate between pages")
    print("   test_5_visible_form_validation_demo  - Form validation errors")
    print("")
    print("🎯 COMPREHENSIVE WORKFLOW TESTS (All scenarios):")
    print("   test_1_user_registration_and_login_workflow  - Complete registration & login flow")
    print("   test_2_invalid_input_validation             - Validation errors for invalid inputs")
    print("   test_3_feedback_submission_workflow         - User login → Submit feedback → Success")
    print("   test_4_invalid_feedback_validation          - Empty feedback blocked by validation")
    print("   test_5_admin_dashboard_workflow             - Admin login → Notification panel")
    print("   test_6_notification_badge_updates           - Mark as read → Badge count decreases")
    print("")
    print("🚀 HEADLESS TESTS (Fast, no visible browser):")
    print("   test_home_page_loads                 - Check home page loads")
    print("   test_registration_page_access        - Check registration page")
    print("   test_login_page_access               - Check login page")
    print("   test_user_registration_workflow      - Complete registration")
    print("   test_user_login_workflow             - Complete login")
    print("   test_admin_login_workflow            - Admin login")
    print("")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="E2E Testing Runner")
    parser.add_argument("--mode", choices=["headless", "visible", "both"], 
                       default="both", help="Testing mode")
    parser.add_argument("--test", help="Run specific test")
    parser.add_argument("--check-app", action="store_true", 
                       help="Check if Flask app is running")
    
    args = parser.parse_args()
    
    print_banner()
    
    # Check Flask app if requested
    if args.check_app:
        if not check_flask_app():
            return 1
        return 0
    
    # Initialize testing database
    if not init_testing_database():
        return 1
    
    # Check Flask app before running tests
    if not check_flask_app():
        return 1
    
    # Show test options if no specific test
    if not args.test:
        show_test_options()
    
    success = True
    
    if args.test:
        # Run specific test
        visible = "visible" in args.test
        success = run_specific_test(args.test, visible)
    elif args.mode == "headless":
        success = run_headless_tests()
    elif args.mode == "visible":
        success = run_visible_tests()
    elif args.mode == "both":
        print("🔄 Running BOTH headless and visible tests...")
        print("=" * 80)
        
        # Run headless first
        print("\n1️⃣ STEP 1: Running Headless Tests")
        headless_success = run_headless_tests()
        
        print("\n" + "=" * 80)
        
        # Run visible tests
        print("\n2️⃣ STEP 2: Running Visible Tests")
        print("   (Chrome browser window will open - watch the automation!)")
        visible_success = run_visible_tests()
        
        success = headless_success and visible_success
    
    print("\n" + "=" * 80)
    if success:
        print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("📸 Check test_screenshots/ for visual evidence")
    else:
        print("❌ SOME TESTS FAILED")
        print("🔍 Check the output above for details")
    
    print("=" * 80)
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
