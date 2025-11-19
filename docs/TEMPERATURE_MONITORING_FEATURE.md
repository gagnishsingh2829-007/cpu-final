# Temperature Monitoring Feature

## ✅ Feature Added Successfully!

A comprehensive system temperature monitoring feature that tracks system temperature in real-time and provides alerts when temperatures reach critical levels.

---

## 🌡️ What It Does

The Temperature Monitoring System:
1. **Monitors System Temperature**: Collects temperature data from available sensors
2. **Tracks Temperature History**: Stores temperature readings in the database
3. **Provides Alerts**: Sends warnings and critical alerts when thresholds are exceeded
4. **Dashboard Display**: Shows current temperature with color-coded status

---

## 📊 Features

### 1. **Real-Time Monitoring**
- Collects temperature data every 30 seconds (configurable)
- Supports multiple temperature sensors
- Stores readings in database for historical analysis

### 2. **Alert System**
- **Warning Alert**: Triggered at 70°C (configurable)
- **Critical Alert**: Triggered at 85°C (configurable)
- Alerts appear in the dashboard and alert system

### 3. **Dashboard Integration**
- Temperature stat card in the stats grid
- Dedicated temperature display section
- Color-coded status indicators:
  - **Blue**: Normal (< 70°C)
  - **Yellow**: Warning (70-85°C)
  - **Red**: Critical (≥ 85°C)

---

## ⚙️ Configuration

Settings in `backend/config.py`:

```python
TEMPERATURE_MONITORING_ENABLED = True          # Enable/disable
TEMPERATURE_COLLECTION_INTERVAL = 30          # Collect every 30 seconds
TEMPERATURE_THRESHOLD_WARNING = 70.0          # Warning at 70°C
TEMPERATURE_THRESHOLD_CRITICAL = 85.0         # Critical at 85°C
```

---

## 📈 Database Schema

### TemperatureReading Table
- `id`: Primary key
- `timestamp`: When reading was taken
- `sensor_label`: Sensor identifier (e.g., 'cpu', 'coretemp')
- `current_temp`: Current temperature in Celsius
- `high_temp`: High threshold from sensor
- `critical_temp`: Critical threshold from sensor

---

## 🌐 API Endpoints

### Get Current Temperature
```
GET /api/temperature/current
```
Returns the most recent temperature reading with sensor information.

**Response:**
```json
{
  "temperature": 45.5,
  "sensor": "coretemp_0",
  "high_threshold": 70.0,
  "critical_threshold": 85.0,
  "timestamp": "2025-11-10T12:00:00"
}
```

### Get Temperature History
```
GET /api/temperature/history?hours=24
```
Returns temperature readings for the specified time period.

---

## 📊 Dashboard Features

### Temperature Stat Card
- Shows current temperature in the stats grid
- Color-coded based on thresholds
- Updates every 10 seconds

### Temperature Display Section
- Large temperature display
- Sensor information
- Status indicator (Normal/Warning/Critical)
- Threshold information

---

## 🔄 How It Works

1. **Data Collection** (Every 30 seconds):
   - Uses `psutil.sensors_temperatures()` to get sensor data
   - Stores readings in database
   - Logs average temperature if multiple sensors

2. **Alert Checking** (Every 30 seconds):
   - Checks latest temperature against thresholds
   - Sends alerts if thresholds exceeded
   - Alerts appear in dashboard

3. **Dashboard Display**:
   - Updates every 30 seconds
   - Shows current temperature
   - Color-coded status
   - Historical data available via API

---

## ⚠️ System Compatibility

### Supported Systems
- **Linux**: Full support via `psutil.sensors_temperatures()`
- **macOS**: Limited support (may not have temperature sensors)
- **Windows**: Limited support (requires WMI, may not work on all systems)

### Graceful Handling
- If temperature sensors are not available, the system:
  - Logs a debug message
  - Shows "Temperature sensors not available" on dashboard
  - Continues operating normally
  - Does not crash or error

---

## 🎯 Example Output

### Normal Temperature
```
Temperature: 45.5°C
Sensor: coretemp_0
Status: Normal
```

### Warning Temperature
```
Temperature: 72.3°C
Sensor: coretemp_0
Status: Warning
Warning: 70.0°C
```

### Critical Temperature
```
Temperature: 87.1°C
Sensor: coretemp_0
Status: CRITICAL
Warning: 70.0°C
Critical: 85.0°C
```

---

## 🚀 Usage

The feature is **automatically enabled** and runs in the background.

### View on Dashboard
1. Open http://localhost:5000
2. View temperature in stats card (top row)
3. Scroll to "System Temperature" section for detailed view

### Configure Detection
Edit `backend/config.py` to adjust:
- Collection frequency
- Warning threshold
- Critical threshold
- Enable/disable feature

---

## 📝 Benefits

1. **Proactive Monitoring**: Tracks temperature before issues occur
2. **Early Warning**: Alerts when temperature approaches critical levels
3. **Historical Data**: Stores readings for trend analysis
4. **System Health**: Helps prevent overheating and hardware damage
5. **User-Friendly**: Clear visual indicators on dashboard

---

## 🔧 Integration

- **CPU Collector**: Automatically collects temperature data
- **Database**: Stores temperature readings for analysis
- **Alert System**: Monitors and alerts on temperature thresholds
- **Dashboard**: Displays current temperature with status
- **API**: Provides programmatic access to temperature data

---

## ✨ Feature Complete!

The Temperature Monitoring System is fully integrated and operational. It will automatically:
- Monitor system temperature
- Store readings in database
- Check thresholds and send alerts
- Display on dashboard with color-coded status

**Status**: ✅ Active and Monitoring

---

*Last Updated: November 10, 2025*

