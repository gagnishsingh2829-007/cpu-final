"""
Configuration file for CPU Monitoring System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
# Store database in backend directory
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BACKEND_DIR, 'cpu_monitoring.db')
DATABASE_URL = os.getenv('DATABASE_URL', f'sqlite:///{DATABASE_PATH}')

# Data Collection Configuration
COLLECTION_INTERVAL = int(os.getenv('COLLECTION_INTERVAL', 2))  # seconds (reduced for more accurate real-time monitoring)
PREDICTION_INTERVAL = int(os.getenv('PREDICTION_INTERVAL', 60))  # seconds

# Alert Configuration
CPU_THRESHOLD_WARNING = float(os.getenv('CPU_THRESHOLD_WARNING', 85.0))  # %
CPU_THRESHOLD_CRITICAL = float(os.getenv('CPU_THRESHOLD_CRITICAL', 90.0))  # %
PREDICTION_THRESHOLD = float(os.getenv('PREDICTION_THRESHOLD', 80.0))  # %

# Anomaly Detection Configuration
ANOMALY_DETECTION_ENABLED = os.getenv('ANOMALY_DETECTION_ENABLED', 'True').lower() == 'true'
ANOMALY_CHECK_INTERVAL = int(os.getenv('ANOMALY_CHECK_INTERVAL', 10))  # seconds
ANOMALY_Z_SCORE_THRESHOLD = float(os.getenv('ANOMALY_Z_SCORE_THRESHOLD', 2.5))  # Standard deviations
ANOMALY_SPIKE_THRESHOLD = float(os.getenv('ANOMALY_SPIKE_THRESHOLD', 50.0))  # % increase in short time
ANOMALY_WINDOW_SIZE = int(os.getenv('ANOMALY_WINDOW_SIZE', 20))  # Number of samples for baseline

# ML Model Configuration
# Get the backend directory path
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.getenv('MODEL_PATH', os.path.join(BACKEND_DIR, 'models', 'cpu_predictor.pkl'))
TRAINING_WINDOW_DAYS = int(os.getenv('TRAINING_WINDOW_DAYS', 3))  # days (reduced for faster training)
PREDICTION_HORIZON_MINUTES = int(os.getenv('PREDICTION_HORIZON_MINUTES', 30))  # minutes

# Alert Channels
ALERT_EMAIL_ENABLED = os.getenv('ALERT_EMAIL_ENABLED', 'False').lower() == 'true'
ALERT_EMAIL_TO = os.getenv('ALERT_EMAIL_TO', '')
ALERT_CONSOLE_ENABLED = os.getenv('ALERT_CONSOLE_ENABLED', 'True').lower() == 'true'

# Flask Configuration
FLASK_HOST = os.getenv('FLASK_HOST', '127.0.0.1')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# Process Monitoring Configuration
PROCESS_MONITORING_ENABLED = os.getenv('PROCESS_MONITORING_ENABLED', 'True').lower() == 'true'
PROCESS_COLLECTION_INTERVAL = int(os.getenv('PROCESS_COLLECTION_INTERVAL', 30))  # seconds
PROCESS_ANALYSIS_INTERVAL = int(os.getenv('PROCESS_ANALYSIS_INTERVAL', 300))  # seconds (5 minutes)
HIGH_LOAD_THRESHOLD = float(os.getenv('HIGH_LOAD_THRESHOLD', 10.0))  # % CPU
PROCESS_ANALYSIS_HOURS = int(os.getenv('PROCESS_ANALYSIS_HOURS', 24))  # hours

# Temperature Monitoring Configuration
TEMPERATURE_MONITORING_ENABLED = os.getenv('TEMPERATURE_MONITORING_ENABLED', 'True').lower() == 'true'
TEMPERATURE_COLLECTION_INTERVAL = int(os.getenv('TEMPERATURE_COLLECTION_INTERVAL', 30))  # seconds
TEMPERATURE_THRESHOLD_WARNING = float(os.getenv('TEMPERATURE_THRESHOLD_WARNING', 70.0))  # Celsius
TEMPERATURE_THRESHOLD_CRITICAL = float(os.getenv('TEMPERATURE_THRESHOLD_CRITICAL', 85.0))  # Celsius

