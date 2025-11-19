"""Test script to run Flask app and capture errors"""
import sys
import os

# Add backend to path
backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_dir)

os.chdir(backend_dir)

try:
    print("Importing app...")
    from app import app
    print("App imported successfully!")
    print(f"Starting Flask server on {app.config.get('HOST', '0.0.0.0')}:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

