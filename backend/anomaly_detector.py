"""
Anomaly Detection Module for CPU Usage
Detects abnormal CPU spikes using statistical methods
"""
import numpy as np
import pandas as pd
from database import Database
import config
import logging
from datetime import datetime, timedelta

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AnomalyDetector:
    """Detects abnormal CPU usage patterns"""
    
    def __init__(self):
        self.db = Database()
    
    def detect_anomalies(self):
        """Main method to detect all types of anomalies"""
        if not config.ANOMALY_DETECTION_ENABLED:
            return []
        
        try:
            # Get recent data for analysis
            recent_data = self.db.get_recent_cpu_data(hours=1)
            if len(recent_data) < config.ANOMALY_WINDOW_SIZE:
                return []
            
            anomalies = []
            
            # Convert to DataFrame for easier analysis
            df = pd.DataFrame([{
                'timestamp': d.timestamp,
                'cpu_percent': d.cpu_percent
            } for d in recent_data])
            
            # Get the latest reading
            latest = recent_data[-1]
            current_cpu = latest.cpu_percent
            
            # 1. Detect statistical outliers (Z-score method)
            z_score_anomaly = self._detect_z_score_anomaly(df, current_cpu)
            if z_score_anomaly:
                anomalies.append(z_score_anomaly)
            
            # 2. Detect sudden spikes (rapid increase)
            spike_anomaly = self._detect_spike_anomaly(df, current_cpu)
            if spike_anomaly:
                anomalies.append(spike_anomaly)
            
            # 3. Detect sudden increases (percentage change)
            increase_anomaly = self._detect_sudden_increase(df, current_cpu)
            if increase_anomaly:
                anomalies.append(increase_anomaly)
            
            # Store detected anomalies
            for anomaly in anomalies:
                self.db.add_anomaly(
                    cpu_value=anomaly['cpu_value'],
                    anomaly_type=anomaly['type'],
                    severity=anomaly['severity'],
                    previous_value=anomaly.get('previous_value'),
                    change_percent=anomaly.get('change_percent'),
                    z_score=anomaly.get('z_score'),
                    message=anomaly['message']
                )
                logger.warning(f"Anomaly detected: {anomaly['message']}")
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return []
    
    def _detect_z_score_anomaly(self, df, current_cpu):
        """Detect anomalies using Z-score (statistical outlier)"""
        try:
            if len(df) < config.ANOMALY_WINDOW_SIZE:
                return None
            
            # Use recent window for baseline
            window = df['cpu_percent'].tail(config.ANOMALY_WINDOW_SIZE)
            mean = window.mean()
            std = window.std()
            
            if std == 0:  # No variation
                return None
            
            # Calculate Z-score
            z_score = (current_cpu - mean) / std
            
            if abs(z_score) >= config.ANOMALY_Z_SCORE_THRESHOLD:
                severity = min(1.0, abs(z_score) / 5.0)  # Normalize to 0-1
                
                anomaly_type = 'statistical_outlier'
                if current_cpu > mean:
                    message = f"STATISTICAL OUTLIER: CPU {current_cpu:.1f}% is {z_score:.2f} standard deviations above mean ({mean:.1f}%)"
                else:
                    message = f"STATISTICAL OUTLIER: CPU {current_cpu:.1f}% is {abs(z_score):.2f} standard deviations below mean ({mean:.1f}%)"
                
                return {
                    'type': anomaly_type,
                    'cpu_value': current_cpu,
                    'severity': severity,
                    'z_score': z_score,
                    'message': message
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error in Z-score detection: {e}")
            return None
    
    def _detect_spike_anomaly(self, df, current_cpu):
        """Detect sudden spikes (rapid increase in short time)"""
        try:
            if len(df) < 5:
                return None
            
            # Check last few readings
            recent = df['cpu_percent'].tail(5).values
            previous_avg = recent[:-1].mean()
            current = recent[-1]
            
            # Calculate percentage increase
            if previous_avg > 0:
                increase = ((current - previous_avg) / previous_avg) * 100
            else:
                increase = 100 if current > 0 else 0
            
            if increase >= config.ANOMALY_SPIKE_THRESHOLD:
                severity = min(1.0, increase / 100.0)  # Normalize to 0-1
                
                return {
                    'type': 'spike',
                    'cpu_value': current_cpu,
                    'severity': severity,
                    'previous_value': previous_avg,
                    'change_percent': increase,
                    'message': f"CPU SPIKE DETECTED: Sudden increase of {increase:.1f}% (from {previous_avg:.1f}% to {current_cpu:.1f}%)"
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error in spike detection: {e}")
            return None
    
    def _detect_sudden_increase(self, df, current_cpu):
        """Detect sudden increases (comparing with previous value)"""
        try:
            if len(df) < 2:
                return None
            
            previous_cpu = df['cpu_percent'].iloc[-2]
            
            if previous_cpu > 0:
                change_percent = ((current_cpu - previous_cpu) / previous_cpu) * 100
            else:
                change_percent = 100 if current_cpu > 0 else 0
            
            # Detect if increase is significant (30% or more)
            if change_percent >= 30 and current_cpu > 20:  # Only flag if CPU is above 20%
                severity = min(1.0, change_percent / 100.0)
                
                return {
                    'type': 'sudden_increase',
                    'cpu_value': current_cpu,
                    'severity': severity,
                    'previous_value': previous_cpu,
                    'change_percent': change_percent,
                    'message': f"SUDDEN INCREASE: CPU jumped {change_percent:.1f}% (from {previous_cpu:.1f}% to {current_cpu:.1f}%)"
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error in sudden increase detection: {e}")
            return None
    
    def get_anomaly_statistics(self, hours=24):
        """Get statistics about detected anomalies"""
        try:
            from datetime import timedelta
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            
            # This would require a query, but for now return recent anomalies
            anomalies = self.db.get_recent_anomalies(limit=1000)
            
            if not anomalies:
                return {
                    'total': 0,
                    'by_type': {},
                    'avg_severity': 0
                }
            
            by_type = {}
            total_severity = 0
            
            for anomaly in anomalies:
                anomaly_type = anomaly.anomaly_type
                if anomaly_type not in by_type:
                    by_type[anomaly_type] = 0
                by_type[anomaly_type] += 1
                total_severity += anomaly.severity
            
            return {
                'total': len(anomalies),
                'by_type': by_type,
                'avg_severity': total_severity / len(anomalies) if anomalies else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting anomaly statistics: {e}")
            return {'total': 0, 'by_type': {}, 'avg_severity': 0}

if __name__ == "__main__":
    detector = AnomalyDetector()
    anomalies = detector.detect_anomalies()
    if anomalies:
        print(f"Detected {len(anomalies)} anomalies:")
        for anomaly in anomalies:
            print(f"  - {anomaly['message']}")
    else:
        print("No anomalies detected")

