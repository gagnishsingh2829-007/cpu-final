"""
Main script to run all components of the CPU monitoring system
This script starts all services in separate threads
"""
import threading
import time
import logging
from cpu_collector import CPUCollector
from alert_system import AlertSystem
from ml_predictor import CpuPredictor
import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_collector():
    """Run CPU data collector"""
    logger.info("Starting CPU collector...")
    collector = CPUCollector()
    try:
        collector.start()
    except KeyboardInterrupt:
        collector.stop()

def run_alert_system():
    """Run alert system"""
    logger.info("Starting alert system...")
    alert_system = AlertSystem()
    try:
        alert_system.start()
    except KeyboardInterrupt:
        alert_system.stop()

def train_model():
    """Train the ML model initially"""
    logger.info("Training initial ML model...")
    predictor = CpuPredictor()
    predictor.train(retrain=False)

if __name__ == "__main__":
    logger.info("="*60)
    logger.info("CPU Usage Monitoring System - Starting All Components")
    logger.info("="*60)
    
    # Train model first (if needed)
    try:
        train_model()
    except Exception as e:
        logger.warning(f"Model training failed: {e}. Continuing anyway...")
    
    # Start collector in a thread
    collector_thread = threading.Thread(target=run_collector, daemon=True)
    collector_thread.start()
    
    # Wait a bit for some data to be collected
    time.sleep(10)
    
    # Start alert system in a thread
    alert_thread = threading.Thread(target=run_alert_system, daemon=True)
    alert_thread.start()
    
    # Start Flask app in main thread
    logger.info("Starting Flask web application...")
    logger.info(f"Dashboard available at http://{config.FLASK_HOST}:{config.FLASK_PORT}")
    
    try:
        import sys
        import os
        # Add backend to path if needed
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        if backend_dir not in sys.path:
            sys.path.insert(0, backend_dir)
        
        from app import app
        app.run(host=config.FLASK_HOST, port=config.FLASK_PORT, debug=config.FLASK_DEBUG)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        logger.info("All components stopped.")

