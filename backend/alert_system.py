"""
Alert System Module
Monitors CPU usage and predictions to send alerts when thresholds are exceeded
"""
import time
import schedule
from database import Database
from ml_predictor import CpuPredictor
from anomaly_detector import AnomalyDetector
import config
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AlertSystem:
    """Alert system for CPU monitoring"""
    
    def __init__(self):
        self.db = Database()
        self.predictor = CpuPredictor()
        self.predictor.load_model()
        self.anomaly_detector = AnomalyDetector()
        self.running = False
    
    def check_cpu_alerts(self):
        """Check current CPU usage and send alerts if needed"""
        try:
            # Get most recent CPU reading
            recent_data = self.db.get_recent_cpu_data(hours=1)
            if not recent_data:
                return
            
            latest = recent_data[-1]
            cpu_percent = latest.cpu_percent
            
            # Check thresholds
            if cpu_percent >= config.CPU_THRESHOLD_CRITICAL:
                self.send_alert(
                    alert_type=2,  # Critical
                    cpu_value=cpu_percent,
                    message=f"CRITICAL: CPU usage is at {cpu_percent:.2f}% (threshold: {config.CPU_THRESHOLD_CRITICAL}%)"
                )
            elif cpu_percent >= config.CPU_THRESHOLD_WARNING:
                self.send_alert(
                    alert_type=1,  # Warning
                    cpu_value=cpu_percent,
                    message=f"WARNING: CPU usage is at {cpu_percent:.2f}% (threshold: {config.CPU_THRESHOLD_WARNING}%)"
                )
        except Exception as e:
            logger.error(f"Error checking CPU alerts: {e}")
    
    def check_prediction_alerts(self):
        """Check predicted CPU usage and send alerts if needed"""
        try:
            # Make prediction
            prediction = self.predictor.predict()
            if not prediction:
                return
            
            predicted_cpu = prediction['predicted_cpu']
            
            # Check prediction threshold
            if predicted_cpu >= config.PREDICTION_THRESHOLD:
                self.send_alert(
                    alert_type=1,  # Warning
                    cpu_value=predicted_cpu,
                    message=f"PREDICTION ALERT: CPU usage predicted to reach {predicted_cpu:.2f}% in {prediction['horizon_minutes']} minutes"
                )
        except Exception as e:
            logger.error(f"Error checking prediction alerts: {e}")
    
    def check_anomalies(self):
        """Check for abnormal CPU spikes and patterns"""
        try:
            if not config.ANOMALY_DETECTION_ENABLED:
                return
            
            anomalies = self.anomaly_detector.detect_anomalies()
            
            # Send alerts for high-severity anomalies
            for anomaly in anomalies:
                if anomaly['severity'] >= 0.7:  # High severity threshold
                    alert_type = 2 if anomaly['severity'] >= 0.9 else 1
                    self.send_alert(
                        alert_type=alert_type,
                        cpu_value=anomaly['cpu_value'],
                        message=f"ANOMALY ALERT: {anomaly['message']}"
                    )
        except Exception as e:
            logger.error(f"Error checking anomalies: {e}")
    
    def send_alert(self, alert_type, cpu_value, message):
        """Send an alert"""
        # Store alert in database
        alert = self.db.add_alert(
            alert_type=alert_type,
            cpu_value=cpu_value,
            message=message
        )
        
        # Log alert
        alert_level = "CRITICAL" if alert_type == 2 else "WARNING"
        logger.warning(f"[{alert_level}] {message}")
        
        # Console output
        if config.ALERT_CONSOLE_ENABLED:
            print(f"\n{'='*60}")
            print(f"[{alert_level}] CPU Alert")
            print(f"Time: {alert.timestamp}")
            print(f"Message: {message}")
            print(f"{'='*60}\n")
        
        # Email alert (if configured)
        if config.ALERT_EMAIL_ENABLED and config.ALERT_EMAIL_TO:
            try:
                self.send_email_alert(alert_type, message)
            except Exception as e:
                logger.error(f"Failed to send email alert: {e}")
    
    def send_email_alert(self, alert_type, message):
        """Send email alert (placeholder - requires email configuration)"""
        # This is a placeholder. In production, use libraries like smtplib
        # or services like SendGrid, AWS SES, etc.
        logger.info(f"Email alert would be sent: {message}")
        pass
    
    def start(self):
        """Start the alert monitoring service"""
        logger.info("Starting alert system...")
        
        # Schedule alert checks
        schedule.every(30).seconds.do(self.check_cpu_alerts)
        schedule.every(config.PREDICTION_INTERVAL).seconds.do(self.check_prediction_alerts)
        schedule.every(config.ANOMALY_CHECK_INTERVAL).seconds.do(self.check_anomalies)
        
        self.running = True
        
        # Initial checks
        self.check_cpu_alerts()
        self.check_prediction_alerts()
        self.check_anomalies()
        
        # Run scheduler
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        """Stop the alert monitoring service"""
        logger.info("Stopping alert system...")
        self.running = False
        self.db.close()

if __name__ == "__main__":
    alert_system = AlertSystem()
    try:
        alert_system.start()
    except KeyboardInterrupt:
        alert_system.stop()

