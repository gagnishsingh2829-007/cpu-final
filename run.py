"""
Main entry point for CPU Monitoring System
Run this from the project root directory: python run.py
"""
import sys
import os

# Get project root and backend directory
project_root = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(project_root, 'backend')

# Add backend to Python path
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Change to backend directory for execution
original_cwd = os.getcwd()
os.chdir(backend_dir)

try:
    # Execute run_all.py as a script
    exec(open('run_all.py').read())
finally:
    # Restore original directory
    os.chdir(original_cwd)
