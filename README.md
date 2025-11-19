# CPU Usage Monitoring System with Predictive Analytics

A comprehensive CPU monitoring system that tracks real-time CPU usage and uses machine learning to predict future CPU load, enabling proactive resource management and preventing system slowdowns.

## 🎯 Project Overview

This system provides:
- **Real-time CPU Monitoring**: Continuous tracking of CPU usage metrics
- **Predictive Analytics**: Machine learning models that forecast future CPU demand
- **Early Alert System**: Proactive notifications when high CPU usage is predicted
- **Interactive Dashboard**: User-friendly web interface with visualizations
- **Anomaly Detection**: Automatic detection of abnormal CPU spikes
- **Scalable Architecture**: Designed to work from small servers to large data centers

## 📁 Project Structure

The project is organized into **Frontend** and **Backend** directories:

```
├── backend/          # Python backend code
│   ├── app.py       # Flask web server
│   ├── config.py    # Configuration
│   ├── models/      # ML models
│   └── ...
├── frontend/         # Web frontend
│   ├── templates/   # HTML templates
│   └── static/      # CSS and JavaScript
└── run.py           # Main entry point
```

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed structure.

## 🚀 Quick Start

### Installation

1. **Install dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Run the system:**
   ```bash
   # From project root
   python run.py
   
   # Or from backend directory
   cd backend
   python run_all.py
   ```

3. **Access dashboard:**
   Open http://localhost:5000 in your browser

## 📋 Features

### Core Features
1. **Accurate Monitoring**: Continuously tracks CPU usage in real-time
2. **Predictive Analytics**: Uses ML to analyze historical data and forecast future CPU load
3. **Early Alerts**: Timely notifications when high CPU usage is predicted
4. **Anomaly Detection**: Automatic detection of CPU spikes and unusual patterns
5. **User-Friendly Interface**: Easy-to-understand dashboards and alerts
6. **Scalability**: Works for different environments, from small servers to large data centers

### Technical Features
- Real-time data collection using `psutil`
- Time-series database storage (SQLite)
- Random Forest ML model for predictions
- RESTful API for data access
- Interactive web dashboard with Chart.js
- Automated alert system with configurable thresholds
- Statistical anomaly detection (Z-score, spike detection)

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    CPU Monitoring System                     │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   Data        │    │   Machine     │    │   Alert       │
│   Collector   │───▶│   Learning    │───▶│   System      │
│               │    │   Predictor   │    │               │
└───────────────┘    └───────────────┘    └───────────────┘
        │                     │                     │
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌───────────────┐
                    │   Database    │
                    │   (SQLite)    │
                    └───────────────┘
                              │
                              ▼
                    ┌───────────────┐
                    │   Web         │
                    │   Dashboard   │
                    │   (Flask)     │
                    └───────────────┘
```

## 📖 Usage

### Running Components

**Option 1: Run All Components (Recommended)**
```bash
python run.py
```

**Option 2: Run Components Separately**

From `backend/` directory:

```bash
# Data Collection
python cpu_collector.py

# Train ML Model
python ml_predictor.py

# Alert System
python alert_system.py

# Web Dashboard
python app.py
```

## ⚙️ Configuration

Configuration is managed through `backend/config.py`. Key settings:

- `COLLECTION_INTERVAL`: How often to collect CPU data (seconds)
- `PREDICTION_INTERVAL`: How often to make predictions (seconds)
- `CPU_THRESHOLD_WARNING`: Warning threshold for CPU usage (%)
- `CPU_THRESHOLD_CRITICAL`: Critical threshold for CPU usage (%)
- `ANOMALY_DETECTION_ENABLED`: Enable/disable anomaly detection
- `ANOMALY_Z_SCORE_THRESHOLD`: Z-score threshold for outliers

## 📊 Dashboard Features

The web dashboard provides:

1. **Real-time Stats Cards**
   - Current CPU usage
   - Predicted CPU usage
   - 24-hour average
   - Active alerts count
   - Anomalies detected

2. **Interactive Charts**
   - CPU usage over time (24 hours)
   - CPU predictions over time

3. **Alert Display**
   - Active alerts with severity levels
   - Timestamp and detailed messages

4. **Anomaly Detection**
   - Recent anomalies with details
   - Severity indicators
   - Anomaly types and statistics

## 🔧 API Endpoints

The Flask API provides the following endpoints:

- `GET /api/cpu/current` - Get current CPU usage
- `GET /api/cpu/history?hours=24` - Get CPU usage history
- `GET /api/cpu/predictions` - Get recent predictions
- `GET /api/cpu/predict?horizon=30` - Make a new prediction
- `GET /api/alerts` - Get active alerts
- `GET /api/anomalies` - Get recent anomalies
- `GET /api/anomalies/stats` - Get anomaly statistics
- `GET /api/stats` - Get system statistics

## 🧪 Machine Learning Model

### Model Details
- **Algorithm**: Random Forest Regressor
- **Features**: 
  - Time-based features (hour, day of week, etc.)
  - Lag features (previous CPU values)
  - Rolling statistics (mean, std, max)
- **Training**: Uses last 7 days of data by default
- **Evaluation**: MAE, RMSE, R² score

## 🔍 Anomaly Detection

The system includes three anomaly detection methods:

1. **Statistical Outlier (Z-Score)**: Detects values >2.5 standard deviations from mean
2. **Spike Detection**: Detects >50% increase in short time
3. **Sudden Increase**: Detects >30% jump between readings

## 📝 Project Structure

See [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) for detailed directory structure.

## 📚 Documentation

All documentation is organized in the `docs/` folder:
- [Quick Start Guide](docs/QUICK_START.md)
- [Setup Instructions](docs/SETUP.md)
- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Project Summary](docs/PROJECT_SUMMARY.md)
- [Anomaly Detection Feature](docs/ANOMALY_DETECTION_FEATURE.md)
- And more...

## 🐛 Troubleshooting

### No data in dashboard
- Ensure `cpu_collector.py` is running
- Check database file exists and has data
- Verify collection interval is appropriate

### Predictions not working
- Train the model first: `python backend/ml_predictor.py`
- Ensure sufficient historical data (at least 100 samples)
- Check model file exists in `backend/models/` directory

### Alerts not triggering
- Verify thresholds in `backend/config.py`
- Check alert system is running
- Review console output for errors

## 📄 License

This project is created for educational purposes as part of an Operating Systems course project.

## 👥 Authors

Created as part of the Operating Systems course project on CPU Usage Monitoring with Predictive Analytics.

## 🙏 Acknowledgments

- `psutil` for system monitoring
- `scikit-learn` for machine learning
- `Flask` for web framework
- `Chart.js` for data visualization

---

**Note**: This is a demonstration project. For production use, consider additional security measures, error handling, and scalability improvements.
