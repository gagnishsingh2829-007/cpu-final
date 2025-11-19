# Process Analyzer Feature - High CPU Load Identification

## ✅ Feature Added Successfully!

A comprehensive process analysis system that identifies applications consistently causing high CPU load and provides actionable remedies to mitigate the issues.

---

## 🔍 What It Does

The Process Analyzer:
1. **Monitors Process CPU Usage**: Tracks individual application CPU consumption
2. **Identifies Problematic Apps**: Finds processes that consistently use high CPU
3. **Provides Remedies**: Suggests specific actions to reduce CPU load
4. **Tracks Patterns**: Analyzes historical data to identify trends

---

## 📊 Detection Methods

### 1. **Consistency Analysis**
- Tracks how often a process exceeds CPU thresholds
- Flags processes that are high CPU >30% of the time
- Identifies persistent resource hogs

### 2. **Severity Scoring**
- Calculates severity score (0-100) based on:
  - Average CPU usage (40% weight)
  - High CPU ratio (30% weight)
  - Peak CPU usage (30% weight)

### 3. **Process-Specific Detection**
- Identifies multiple instances of same process
- Tracks memory usage alongside CPU
- Monitors recent vs. historical patterns

---

## 💡 Remedy System

The system provides **context-aware remedies** based on:

### General Remedies
- **High CPU Usage**: Restart, update, check for legitimate tasks
- **Multiple Instances**: Close duplicates, review startup programs
- **High Memory**: Check for leaks, restart application

### Application-Specific Remedies

#### Browsers (Chrome, Chromium)
- Close unused tabs
- Disable unnecessary extensions
- Clear cache and cookies
- Use browser task manager

#### Python Processes
- Review inefficient loops
- Check for blocking I/O
- Use multiprocessing
- Profile code for bottlenecks

#### Java Applications
- Check JVM memory settings
- Review configuration
- Update Java runtime
- Check for memory leaks

#### Node.js Processes
- Check for memory leaks
- Review event loop blocking
- Use worker threads
- Update to latest LTS

#### Code Editors (VS Code, etc.)
- Disable unnecessary extensions
- Close unused workspace folders
- Reduce file watcher scope
- Check for large file indexing

---

## ⚙️ Configuration

Settings in `backend/config.py`:

```python
PROCESS_MONITORING_ENABLED = True          # Enable/disable
PROCESS_COLLECTION_INTERVAL = 30          # Collect every 30 seconds
PROCESS_ANALYSIS_INTERVAL = 300           # Analyze every 5 minutes
HIGH_LOAD_THRESHOLD = 10.0                # % CPU threshold
PROCESS_ANALYSIS_HOURS = 24               # Analysis window
```

---

## 📈 Database Schema

### ProcessReading Table
- `id`: Primary key
- `timestamp`: When reading was taken
- `pid`: Process ID
- `process_name`: Application name
- `cpu_percent`: CPU usage percentage
- `memory_percent`: Memory usage percentage
- `username`: Process owner

---

## 🌐 API Endpoints

### Get Current Top Processes
```
GET /api/processes/top?limit=10
```
Returns current top CPU-consuming processes.

### Get High-Load Processes with Remedies
```
GET /api/processes/high-load?hours=24
```
Returns processes consistently causing high CPU load with remedies.

### Comprehensive Analysis
```
GET /api/processes/analyze?hours=24
```
Returns both current top processes and historical analysis.

---

## 📊 Dashboard Features

### High CPU Load Applications Section
- **Process Cards**: Color-coded by severity
  - Red: Critical (≥70 severity)
  - Yellow: Warning (40-69 severity)
  - Blue: Info (<40 severity)

- **Process Information**:
  - Process name and instance count
  - Average, max, and recent CPU usage
  - Severity score
  - High CPU ratio
  - Memory usage

- **Remedies Display**:
  - Categorized by type (critical, warning, info)
  - Detailed descriptions
  - Actionable recommendations
  - Application-specific advice

---

## 🔄 How It Works

1. **Data Collection** (Every 30 seconds):
   - Collects CPU usage for top 20 processes
   - Stores in database with timestamp

2. **Analysis** (Every 5 minutes):
   - Analyzes last 24 hours of data
   - Groups by process name
   - Calculates statistics and severity

3. **Remedy Generation**:
   - Applies general rules
   - Adds application-specific advice
   - Prioritizes by severity

4. **Dashboard Display**:
   - Updates every 30 seconds
   - Shows top problematic processes
   - Displays remedies with actions

---

## 🎯 Example Output

```json
{
  "process_name": "chrome.exe",
  "avg_cpu": 25.5,
  "max_cpu": 85.2,
  "recent_cpu": 30.1,
  "high_cpu_ratio": 0.45,
  "avg_memory": 12.3,
  "instance_count": 8,
  "severity": 65.2,
  "remedies": [
    {
      "type": "info",
      "title": "Browser Optimization",
      "description": "Browser processes can consume significant CPU.",
      "actions": [
        "Close unused tabs",
        "Disable unnecessary browser extensions",
        "Clear browser cache and cookies"
      ]
    }
  ]
}
```

---

## 🚀 Usage

The feature is **automatically enabled** and runs in the background.

### View on Dashboard
1. Open http://localhost:5000
2. Scroll to "High CPU Load Applications" section
3. View problematic processes and remedies

### Configure Detection
Edit `backend/config.py` to adjust:
- Collection frequency
- Analysis window
- CPU threshold
- Enable/disable feature

---

## 📝 Benefits

1. **Proactive Identification**: Finds CPU hogs before they cause problems
2. **Actionable Advice**: Provides specific remedies, not just alerts
3. **Context-Aware**: Application-specific recommendations
4. **Historical Analysis**: Identifies patterns over time
5. **User-Friendly**: Clear display with severity indicators

---

## 🔧 Integration

- **CPU Collector**: Automatically collects process data
- **Database**: Stores process readings for analysis
- **Dashboard**: Displays results with remedies
- **API**: Provides programmatic access

---

## ✨ Feature Complete!

The Process Analyzer is fully integrated and operational. It will automatically:
- Monitor process CPU usage
- Identify consistently high-load applications
- Generate context-aware remedies
- Display results on the dashboard

**Status**: ✅ Active and Monitoring

---

*Last Updated: November 10, 2025*

