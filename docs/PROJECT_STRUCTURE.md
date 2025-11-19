# Project Structure

## 📁 Directory Organization

The project is now organized into **Frontend** and **Backend** directories for better separation of concerns.

```
operating system project/
├── backend/                    # Backend Python code
│   ├── __init__.py
│   ├── app.py                 # Flask web application
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database models and operations
│   ├── cpu_collector.py       # CPU data collection
│   ├── ml_predictor.py        # ML prediction model
│   ├── alert_system.py        # Alert monitoring system
│   ├── anomaly_detector.py    # Anomaly detection
│   ├── run_all.py             # Main runner for all components
│   ├── test_system.py         # System testing script
│   ├── requirements.txt       # Python dependencies
│   ├── models/                # ML model storage
│   │   └── cpu_predictor.pkl
│   └── cpu_monitoring.db      # SQLite database (created at runtime)
│
├── frontend/                   # Frontend web files
│   ├── templates/              # HTML templates
│   │   └── dashboard.html
│   └── static/                # Static assets
│       ├── css/
│       │   └── dashboard.css
│       └── js/
│           └── dashboard.js
│
├── run.py                      # Main entry point (run from root)
│
├── docs/                      # Documentation files
│   ├── README.md             # Documentation index
│   ├── QUICK_START.md        # Quick start guide
│   ├── SETUP.md              # Setup instructions
│   ├── ARCHITECTURE.md       # System architecture
│   └── ...                   # Other documentation
│
└── README.md                  # Main project README (root)
```

---

## 🚀 Running the Project

### Option 1: From Root Directory (Recommended)
```bash
python run.py
```

### Option 2: From Backend Directory
```bash
cd backend
python run_all.py
```

### Option 3: Individual Components
```bash
cd backend
python cpu_collector.py    # Data collection
python ml_predictor.py     # Train model
python alert_system.py     # Alert system
python app.py              # Web dashboard only
```

---

## 📦 Backend Structure

### Core Modules
- **app.py**: Flask web server with REST API endpoints
- **config.py**: Centralized configuration management
- **database.py**: SQLAlchemy models and database operations
- **cpu_collector.py**: Real-time CPU data collection
- **ml_predictor.py**: Machine learning model for predictions
- **alert_system.py**: Alert monitoring and notification system
- **anomaly_detector.py**: Anomaly detection algorithms

### Data Storage
- **models/**: Trained ML models (`.pkl` files)
- **cpu_monitoring.db**: SQLite database (created automatically)

---

## 🎨 Frontend Structure

### Templates
- **dashboard.html**: Main dashboard page with all visualizations

### Static Assets
- **css/dashboard.css**: Dashboard styling
- **js/dashboard.js**: Client-side JavaScript for real-time updates

---

## 🔧 Configuration

All configuration is in `backend/config.py`:
- Database paths are relative to backend directory
- Model paths are relative to backend directory
- Flask template/static folders point to frontend directory

---

## 📝 File Paths

### Backend Paths
- Database: `backend/cpu_monitoring.db`
- Models: `backend/models/`
- Config: `backend/config.py`

### Frontend Paths
- Templates: `frontend/templates/`
- Static CSS: `frontend/static/css/`
- Static JS: `frontend/static/js/`

---

## 🔄 Migration Notes

If you had the project running before:
1. Database will be created in `backend/` directory on first run
2. Old database in root can be moved manually (when not in use)
3. All Python imports remain the same (relative imports)
4. Flask automatically finds templates/static in frontend/

---

## ✅ Benefits of This Structure

1. **Separation of Concerns**: Clear split between frontend and backend
2. **Better Organization**: Easier to navigate and maintain
3. **Scalability**: Easy to add more frontend frameworks or backend services
4. **Deployment**: Can deploy frontend and backend separately if needed
5. **Team Collaboration**: Frontend and backend developers can work independently

---

*Last Updated: November 10, 2025*

