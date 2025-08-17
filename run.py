#!/usr/bin/env python3
"""
Simple run script for the Flask application with SocketIO support
"""
import os
from app import create_app, socketio
from config import TestingConfig

# Check if we should use testing database
if os.environ.get('USE_TESTING_DB'):
    print("🧪 Using testing database for E2E tests")
    app = create_app(TestingConfig)
else:
    app = create_app()

if __name__ == '__main__':
    socketio.run(app, debug=False, host='0.0.0.0', port=5000)
