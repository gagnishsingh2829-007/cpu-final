"""
Database module for storing CPU usage data
"""
from sqlalchemy import create_engine, Column, Float, DateTime, Integer, String, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import config
import json

Base = declarative_base()

class CPUUsage(Base):
    """CPU Usage data model"""
    __tablename__ = 'cpu_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    cpu_percent = Column(Float, nullable=False)
    cpu_count = Column(Integer, nullable=False)
    per_cpu_percent = Column(Float)  # Average per-core usage
    
    def __repr__(self):
        return f"<CPUUsage(timestamp={self.timestamp}, cpu_percent={self.cpu_percent})>"

class Prediction(Base):
    """CPU Prediction data model"""
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    predicted_cpu = Column(Float, nullable=False)
    prediction_horizon = Column(Integer, nullable=False)  # minutes ahead
    confidence = Column(Float)  # Model confidence score
    
    def __repr__(self):
        return f"<Prediction(timestamp={self.timestamp}, predicted_cpu={self.predicted_cpu})>"

class Alert(Base):
    """Alert data model"""
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    alert_type = Column(Integer, nullable=False)  # 1=Warning, 2=Critical
    cpu_value = Column(Float, nullable=False)
    message = Column(String, nullable=False)
    resolved = Column(Integer, default=0)  # 0=Active, 1=Resolved
    
    def __repr__(self):
        return f"<Alert(timestamp={self.timestamp}, alert_type={self.alert_type}, cpu_value={self.cpu_value})>"

class Anomaly(Base):
    """Anomaly detection data model"""
    __tablename__ = 'anomalies'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    cpu_value = Column(Float, nullable=False)
    anomaly_type = Column(String, nullable=False)  # 'spike', 'sudden_increase', 'statistical_outlier'
    severity = Column(Float, nullable=False)  # 0-1 score
    previous_value = Column(Float)
    change_percent = Column(Float)
    z_score = Column(Float)
    message = Column(String, nullable=False)
    
    def __repr__(self):
        return f"<Anomaly(timestamp={self.timestamp}, type={self.anomaly_type}, cpu={self.cpu_value})>"

class ProcessReading(Base):
    """Process CPU usage data model"""
    __tablename__ = 'process_readings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    pid = Column(Integer, nullable=False, index=True)
    process_name = Column(String, nullable=False, index=True)
    cpu_percent = Column(Float, nullable=False)
    memory_percent = Column(Float)
    username = Column(String)
    
    def __repr__(self):
        return f"<ProcessReading(pid={self.pid}, name={self.process_name}, cpu={self.cpu_percent})>"

class TemperatureReading(Base):
    """System temperature data model"""
    __tablename__ = 'temperature_readings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    sensor_label = Column(String, nullable=False, index=True)  # e.g., 'cpu', 'coretemp', etc.
    current_temp = Column(Float, nullable=False)  # Current temperature in Celsius
    high_temp = Column(Float)  # High threshold
    critical_temp = Column(Float)  # Critical threshold
    
    def __repr__(self):
        return f"<TemperatureReading(sensor={self.sensor_label}, temp={self.current_temp}°C)>"

class CoreUsage(Base):
    """Per-core CPU usage data model"""
    __tablename__ = 'core_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    core_number = Column(Integer, nullable=False, index=True)
    cpu_percent = Column(Float, nullable=False)
    
    def __repr__(self):
        return f"<CoreUsage(core={self.core_number}, cpu={self.cpu_percent}%)>"

class ThreadReading(Base):
    """Thread-level CPU usage data model"""
    __tablename__ = 'thread_readings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    pid = Column(Integer, nullable=False, index=True)
    process_name = Column(String, nullable=False, index=True)
    thread_id = Column(Integer, nullable=False)
    cpu_percent = Column(Float, nullable=False)
    thread_name = Column(String)
    
    def __repr__(self):
        return f"<ThreadReading(pid={self.pid}, tid={self.thread_id}, cpu={self.cpu_percent}%)>"

class MemoryUsage(Base):
    """RAM/Memory usage data model"""
    __tablename__ = 'memory_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    total = Column(Float, nullable=False)  # Total memory in bytes
    available = Column(Float, nullable=False)  # Available memory in bytes
    used = Column(Float, nullable=False)  # Used memory in bytes
    percent = Column(Float, nullable=False)  # Memory usage percentage
    free = Column(Float)  # Free memory in bytes
    cached = Column(Float)  # Cached memory in bytes (if available)
    buffers = Column(Float)  # Buffers in bytes (if available)
    
    def __repr__(self):
        return f"<MemoryUsage(timestamp={self.timestamp}, percent={self.percent}%)>"

class GPUUsage(Base):
    """GPU usage data model"""
    __tablename__ = 'gpu_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    gpu_id = Column(Integer, nullable=False, index=True, default=0)
    gpu_name = Column(String)
    utilization_percent = Column(Float)  # GPU utilization percentage
    memory_used = Column(Float)  # Memory used in MB
    memory_total = Column(Float)  # Total memory in MB
    memory_percent = Column(Float)  # Memory usage percentage
    temperature = Column(Float)  # GPU temperature in Celsius
    power_draw = Column(Float)  # Power draw in watts
    
    def __repr__(self):
        return f"<GPUUsage(gpu_id={self.gpu_id}, utilization={self.utilization_percent}%)>"

class Database:
    """Database manager class"""
    
    def __init__(self):
        self.engine = create_engine(config.DATABASE_URL, echo=False)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def add_cpu_reading(self, cpu_percent, cpu_count, per_cpu_percent=None):
        """Add a new CPU usage reading"""
        reading = CPUUsage(
            timestamp=datetime.utcnow(),
            cpu_percent=cpu_percent,
            cpu_count=cpu_count,
            per_cpu_percent=per_cpu_percent
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def add_prediction(self, predicted_cpu, prediction_horizon, confidence=None):
        """Add a new prediction"""
        prediction = Prediction(
            timestamp=datetime.utcnow(),
            predicted_cpu=predicted_cpu,
            prediction_horizon=prediction_horizon,
            confidence=confidence
        )
        self.session.add(prediction)
        self.session.commit()
        return prediction
    
    def add_alert(self, alert_type, cpu_value, message):
        """Add a new alert"""
        alert = Alert(
            timestamp=datetime.utcnow(),
            alert_type=alert_type,
            cpu_value=cpu_value,
            message=message,
            resolved=0
        )
        self.session.add(alert)
        self.session.commit()
        return alert
    
    def get_recent_cpu_data(self, hours=24):
        """Get recent CPU data for the last N hours"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(CPUUsage).filter(
            CPUUsage.timestamp >= cutoff
        ).order_by(CPUUsage.timestamp).all()
    
    def get_cpu_data_for_training(self, days=7):
        """Get CPU data for ML model training"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        return self.session.query(CPUUsage).filter(
            CPUUsage.timestamp >= cutoff
        ).order_by(CPUUsage.timestamp).all()
    
    def get_recent_predictions(self, limit=100):
        """Get recent predictions"""
        return self.session.query(Prediction).order_by(
            Prediction.timestamp.desc()
        ).limit(limit).all()
    
    def get_active_alerts(self):
        """Get all active (unresolved) alerts"""
        return self.session.query(Alert).filter(
            Alert.resolved == 0
        ).order_by(Alert.timestamp.desc()).all()
    
    def add_anomaly(self, cpu_value, anomaly_type, severity, previous_value=None, 
                    change_percent=None, z_score=None, message=""):
        """Add a new anomaly detection"""
        anomaly = Anomaly(
            timestamp=datetime.utcnow(),
            cpu_value=cpu_value,
            anomaly_type=anomaly_type,
            severity=severity,
            previous_value=previous_value,
            change_percent=change_percent,
            z_score=z_score,
            message=message
        )
        self.session.add(anomaly)
        self.session.commit()
        return anomaly
    
    def get_recent_anomalies(self, limit=50):
        """Get recent anomalies"""
        return self.session.query(Anomaly).order_by(
            Anomaly.timestamp.desc()
        ).limit(limit).all()
    
    def get_anomalies_by_type(self, anomaly_type, limit=50):
        """Get recent anomalies of a specific type"""
        return self.session.query(Anomaly).filter(
            Anomaly.anomaly_type == anomaly_type
        ).order_by(Anomaly.timestamp.desc()).limit(limit).all()
    
    def add_process_reading(self, pid, process_name, cpu_percent, memory_percent=None, username=None):
        """Add a new process CPU reading"""
        reading = ProcessReading(
            timestamp=datetime.utcnow(),
            pid=pid,
            process_name=process_name,
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            username=username
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_process_readings_since(self, cutoff_time, limit=10000):
        """Get process readings since a specific time"""
        return self.session.query(ProcessReading).filter(
            ProcessReading.timestamp >= cutoff_time
        ).order_by(ProcessReading.timestamp).limit(limit).all()
    
    def get_process_readings_by_name(self, process_name, hours=24):
        """Get process readings for a specific process name"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(ProcessReading).filter(
            ProcessReading.process_name == process_name,
            ProcessReading.timestamp >= cutoff
        ).order_by(ProcessReading.timestamp).all()
    
    def add_temperature_reading(self, sensor_label, current_temp, high_temp=None, critical_temp=None):
        """Add a new temperature reading"""
        reading = TemperatureReading(
            timestamp=datetime.utcnow(),
            sensor_label=sensor_label,
            current_temp=current_temp,
            high_temp=high_temp,
            critical_temp=critical_temp
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_recent_temperature_data(self, hours=24):
        """Get recent temperature data for the last N hours"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(TemperatureReading).filter(
            TemperatureReading.timestamp >= cutoff
        ).order_by(TemperatureReading.timestamp.desc()).all()
    
    def get_latest_temperature(self):
        """Get the most recent temperature reading"""
        return self.session.query(TemperatureReading).order_by(
            TemperatureReading.timestamp.desc()
        ).first()
    
    def add_core_reading(self, core_number, cpu_percent):
        """Add a per-core CPU usage reading"""
        reading = CoreUsage(
            timestamp=datetime.utcnow(),
            core_number=core_number,
            cpu_percent=cpu_percent
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_recent_core_data(self, hours=1):
        """Get recent per-core CPU data"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(CoreUsage).filter(
            CoreUsage.timestamp >= cutoff
        ).order_by(CoreUsage.timestamp, CoreUsage.core_number).all()
    
    def get_latest_core_data(self):
        """Get the most recent per-core readings"""
        # Get the latest timestamp
        latest = self.session.query(CoreUsage).order_by(
            CoreUsage.timestamp.desc()
        ).first()
        if not latest:
            return []
        # Get all cores for that timestamp
        return self.session.query(CoreUsage).filter(
            CoreUsage.timestamp == latest.timestamp
        ).order_by(CoreUsage.core_number).all()
    
    def add_thread_reading(self, pid, process_name, thread_id, cpu_percent, thread_name=None):
        """Add a thread-level CPU usage reading"""
        reading = ThreadReading(
            timestamp=datetime.utcnow(),
            pid=pid,
            process_name=process_name,
            thread_id=thread_id,
            cpu_percent=cpu_percent,
            thread_name=thread_name
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_threads_by_pid(self, pid, limit=50):
        """Get recent thread readings for a specific process"""
        return self.session.query(ThreadReading).filter(
            ThreadReading.pid == pid
        ).order_by(ThreadReading.timestamp.desc(), ThreadReading.cpu_percent.desc()).limit(limit).all()
    
    def get_top_threads(self, limit=20):
        """Get top CPU-consuming threads"""
        return self.session.query(ThreadReading).order_by(
            ThreadReading.timestamp.desc(),
            ThreadReading.cpu_percent.desc()
        ).limit(limit).all()
    
    def add_memory_reading(self, total, available, used, percent, free=None, cached=None, buffers=None):
        """Add a memory usage reading"""
        reading = MemoryUsage(
            timestamp=datetime.utcnow(),
            total=total,
            available=available,
            used=used,
            percent=percent,
            free=free,
            cached=cached,
            buffers=buffers
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_recent_memory_data(self, hours=24):
        """Get recent memory usage data"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(MemoryUsage).filter(
            MemoryUsage.timestamp >= cutoff
        ).order_by(MemoryUsage.timestamp).all()
    
    def get_latest_memory(self):
        """Get the most recent memory reading"""
        return self.session.query(MemoryUsage).order_by(
            MemoryUsage.timestamp.desc()
        ).first()
    
    def add_gpu_reading(self, gpu_id=0, gpu_name=None, utilization_percent=None, 
                       memory_used=None, memory_total=None, memory_percent=None,
                       temperature=None, power_draw=None):
        """Add a GPU usage reading"""
        reading = GPUUsage(
            timestamp=datetime.utcnow(),
            gpu_id=gpu_id,
            gpu_name=gpu_name,
            utilization_percent=utilization_percent,
            memory_used=memory_used,
            memory_total=memory_total,
            memory_percent=memory_percent,
            temperature=temperature,
            power_draw=power_draw
        )
        self.session.add(reading)
        self.session.commit()
        return reading
    
    def get_recent_gpu_data(self, hours=24, gpu_id=0):
        """Get recent GPU usage data"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(GPUUsage).filter(
            GPUUsage.timestamp >= cutoff,
            GPUUsage.gpu_id == gpu_id
        ).order_by(GPUUsage.timestamp).all()
    
    def get_latest_gpu(self, gpu_id=0):
        """Get the most recent GPU reading"""
        return self.session.query(GPUUsage).filter(
            GPUUsage.gpu_id == gpu_id
        ).order_by(GPUUsage.timestamp.desc()).first()
    
    def get_all_gpus(self):
        """Get list of all GPU IDs"""
        return self.session.query(GPUUsage.gpu_id).distinct().all()
    
    def close(self):
        """Close database session"""
        self.session.close()

