# Setup and Installation Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Complete System

The easiest way to run all components:

```bash
python run_all.py
```

This will:
- Train the ML model (if needed)
- Start CPU data collection
- Start the alert system
- Start the web dashboard

Access the dashboard at: `http://localhost:5000`

### 3. Run Components Individually

If you prefer to run components separately:

**Terminal 1 - Data Collection:**
```bash
python cpu_collector.py
```

**Terminal 2 - Train Model (run once, or periodically):**
```bash
python ml_predictor.py
```

**Terminal 3 - Alert System:**
```bash
python alert_system.py
```

**Terminal 4 - Web Dashboard:**
```bash
python app.py
```

## First Time Setup

### Step 1: Collect Initial Data

Before the ML model can make predictions, you need some historical data:

1. Start the data collector:
   ```bash
   python cpu_collector.py
   ```

2. Let it run for at least 30 minutes to collect sufficient data (100+ samples)

3. Stop the collector (Ctrl+C)

### Step 2: Train the Model

```bash
python ml_predictor.py
```

This will:
- Load historical data from the database
- Train the Random Forest model
- Save the model to `models/cpu_predictor.pkl`
- Display model performance metrics

### Step 3: Start All Services

```bash
python run_all.py
```

## Configuration

Edit `config.py` or create a `.env` file to customize:

- Collection intervals
- Alert thresholds
- Model parameters
- Flask server settings

Example `.env` file:
```env
COLLECTION_INTERVAL=5
CPU_THRESHOLD_WARNING=70.0
CPU_THRESHOLD_CRITICAL=90.0
PREDICTION_THRESHOLD=80.0
```

## Troubleshooting

### Issue: "No data available" in dashboard

**Solution**: Make sure `cpu_collector.py` is running and has collected some data.

### Issue: "Model not found" or prediction errors

**Solution**: Train the model first:
```bash
python ml_predictor.py
```

### Issue: Database errors

**Solution**: Delete the database file and restart:
```bash
rm cpu_monitoring.db
python run_all.py
```

### Issue: Port already in use

**Solution**: Change the port in `config.py`:
```python
FLASK_PORT = 5001
```

## System Requirements

- Python 3.8+
- Windows/Linux/macOS
- At least 100MB free disk space
- Internet connection (for Chart.js CDN)

## Production Deployment

For production use:

1. Use a production WSGI server:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. Use a proper database (PostgreSQL, MySQL):
   - Update `DATABASE_URL` in config
   - Update SQLAlchemy connection string

3. Set up process management:
   - Use `supervisord` or `systemd`
   - Or use Docker containers

4. Configure reverse proxy (nginx, Apache)

5. Set up monitoring and logging

6. Enable email alerts (configure SMTP)

## Next Steps

- Read `README.md` for project overview
- Read `ARCHITECTURE.md` for system design details
- Customize thresholds in `config.py`
- Explore the dashboard at `http://localhost:5000`

