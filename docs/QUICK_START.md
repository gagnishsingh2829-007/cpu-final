# Quick Start Guide - CPU Monitoring System

## ✅ System Status

Your system has been set up and tested! Here's what's ready:

- ✅ Dependencies installed
- ✅ Database initialized
- ✅ System components tested
- ✅ Data collector started

## 🚀 Next Steps

### Option 1: Run Complete System (Recommended)

Open a new terminal and run:
```bash
python run_all.py
```

This will start:
- CPU data collector
- Alert system  
- Web dashboard

Then open your browser to: **http://localhost:5000**

### Option 2: Run Components Separately

**Terminal 1 - Data Collection:**
```bash
python cpu_collector.py
```

**Terminal 2 - Alert System:**
```bash
python alert_system.py
```

**Terminal 3 - Web Dashboard:**
```bash
python app.py
```

Then open: **http://localhost:5000**

## 📊 Using the Dashboard

1. **View Real-time CPU Usage**
   - Current CPU percentage is displayed at the top
   - Chart shows CPU usage over the last 24 hours

2. **See Predictions**
   - After collecting 30+ minutes of data, predictions will appear
   - Train the model: `python ml_predictor.py`

3. **Monitor Alerts**
   - Active alerts appear in the alerts section
   - Alerts trigger when CPU exceeds thresholds

## 🎯 Important Notes

### Initial Data Collection
- The ML model needs at least **100 samples** (about 8-10 minutes) to train
- For better predictions, collect data for **30+ minutes**
- After collecting data, train the model: `python ml_predictor.py`

### Model Training
Once you have enough data:
```bash
python ml_predictor.py
```

This will:
- Train the Random Forest model
- Save it to `models/cpu_predictor.pkl`
- Show model performance metrics

### Configuration
Edit `config.py` to customize:
- Collection intervals (default: 5 seconds)
- Alert thresholds (Warning: 70%, Critical: 90%)
- Prediction horizon (default: 30 minutes)

## 🔍 Troubleshooting

### Dashboard shows "No data available"
- Make sure `cpu_collector.py` is running
- Wait a few seconds for data to be collected

### Predictions not working
- Train the model: `python ml_predictor.py`
- Ensure you have at least 100 data samples

### Port 5000 already in use
- Change port in `config.py`: `FLASK_PORT = 5001`
- Or stop the process using port 5000

## 📈 What to Expect

1. **First 5-10 minutes**: Data collection, basic monitoring
2. **After 10 minutes**: Train model, start seeing predictions
3. **Ongoing**: Real-time monitoring, predictions, and alerts

## 🎉 You're All Set!

The system is ready to monitor your CPU usage with predictive analytics. 

**Access the dashboard:** http://localhost:5000

Enjoy monitoring! 🖥️📊

