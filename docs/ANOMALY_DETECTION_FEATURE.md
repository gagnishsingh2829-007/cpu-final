# Anomaly Detection Feature - CPU Spike Detection

## ✅ Feature Added Successfully!

A comprehensive anomaly detection system has been integrated into the CPU monitoring platform to detect abnormal CPU spikes and unusual patterns.

---

## 🔍 Detection Methods

The system uses three statistical methods to detect anomalies:

### 1. **Statistical Outlier Detection (Z-Score)**
- Uses Z-score analysis to identify values that deviate significantly from the mean
- Threshold: 2.5 standard deviations (configurable)
- Detects both high and low outliers
- Example: CPU jumps from 20% to 80% when average is 25%

### 2. **Spike Detection**
- Detects rapid increases in CPU usage over a short time window
- Compares current value with recent average
- Threshold: 50% increase (configurable)
- Example: CPU increases from 30% to 80% in a few seconds

### 3. **Sudden Increase Detection**
- Monitors percentage change between consecutive readings
- Flags significant jumps (30%+ increase)
- Only triggers if CPU is above 20% (to avoid false positives)
- Example: CPU jumps from 40% to 70% between readings

---

## ⚙️ Configuration

New settings in `config.py`:

```python
ANOMALY_DETECTION_ENABLED = True          # Enable/disable anomaly detection
ANOMALY_CHECK_INTERVAL = 10              # Check every 10 seconds
ANOMALY_Z_SCORE_THRESHOLD = 2.5          # Standard deviations
ANOMALY_SPIKE_THRESHOLD = 50.0           # % increase for spike
ANOMALY_WINDOW_SIZE = 20                 # Samples for baseline
```

---

## 📊 Database Schema

New `Anomaly` table stores:
- `timestamp` - When anomaly was detected
- `cpu_value` - CPU percentage at detection
- `anomaly_type` - Type: 'spike', 'sudden_increase', 'statistical_outlier'
- `severity` - Severity score (0-1)
- `previous_value` - Previous CPU value
- `change_percent` - Percentage change
- `z_score` - Z-score (for statistical outliers)
- `message` - Human-readable description

---

## 🔔 Alert Integration

- High-severity anomalies (≥0.7) automatically trigger alerts
- Critical anomalies (≥0.9) generate critical alerts
- Anomalies are logged and stored in database
- Console notifications for detected anomalies

---

## 🌐 API Endpoints

### Get Recent Anomalies
```
GET /api/anomalies?limit=50
```
Returns list of recent anomalies with details.

### Get Anomaly Statistics
```
GET /api/anomalies/stats?hours=24
```
Returns statistics about anomalies in the last N hours.

---

## 📈 Dashboard Features

### Stats Card
- Shows count of anomalies detected in last 24 hours
- Updates automatically

### Anomalies Section
- Displays recent anomalies (last 10)
- Color-coded by severity:
  - **Red**: High severity (≥80%)
  - **Yellow**: Medium severity (50-79%)
  - **Blue**: Low severity (<50%)
- Shows:
  - Anomaly type
  - Timestamp
  - CPU value
  - Severity percentage
  - Change details (if applicable)

---

## 🎯 How It Works

1. **Data Collection**: CPU data collected every 5 seconds
2. **Anomaly Check**: Every 10 seconds, system analyzes recent data
3. **Detection**: Three algorithms check for different anomaly patterns
4. **Storage**: Detected anomalies stored in database
5. **Alerting**: High-severity anomalies trigger alerts
6. **Display**: Dashboard shows anomalies in real-time

---

## 📈 Example Scenarios

### Scenario 1: Sudden CPU Spike
- Normal: 25% CPU
- Spike: 85% CPU in 10 seconds
- Detection: **Spike anomaly** detected
- Alert: Warning alert generated

### Scenario 2: Statistical Outlier
- Average: 30% CPU (std dev: 10%)
- Current: 65% CPU
- Z-score: 3.5 (above 2.5 threshold)
- Detection: **Statistical outlier** detected
- Alert: Warning alert generated

### Scenario 3: Gradual Increase
- Previous: 40% CPU
- Current: 75% CPU
- Change: 87.5% increase
- Detection: **Sudden increase** detected
- Alert: Warning alert generated

---

## 🔧 Integration Points

### Alert System (`alert_system.py`)
- Calls anomaly detector every 10 seconds
- Processes detected anomalies
- Generates alerts for high-severity cases

### Web Dashboard (`app.py`)
- New API endpoints for anomaly data
- Stats include anomaly count
- Real-time anomaly display

### Database (`database.py`)
- New `Anomaly` model
- Methods to add/retrieve anomalies
- Query by type and time range

---

## 🚀 Usage

The feature is **automatically enabled** and runs in the background. No additional setup required!

### View Anomalies
1. Open dashboard: http://localhost:5000
2. Scroll to "Detected Anomalies" section
3. View recent anomalies with details

### Configure Detection
Edit `config.py` to adjust:
- Detection sensitivity (Z-score threshold)
- Spike threshold percentage
- Check interval

### Disable Feature
Set in `config.py`:
```python
ANOMALY_DETECTION_ENABLED = False
```

---

## 📝 Benefits

1. **Proactive Detection**: Identifies issues before they cause problems
2. **Multiple Methods**: Three detection algorithms for comprehensive coverage
3. **Severity Scoring**: Prioritizes anomalies by severity
4. **Historical Tracking**: All anomalies stored for analysis
5. **Real-time Display**: Dashboard shows anomalies as they occur
6. **Alert Integration**: High-severity anomalies trigger alerts automatically

---

## 🎉 Feature Complete!

The anomaly detection system is fully integrated and operational. It will automatically detect abnormal CPU spikes and patterns, providing early warning of potential issues.

**Status**: ✅ Active and Monitoring

---

*Last Updated: November 9, 2025*

