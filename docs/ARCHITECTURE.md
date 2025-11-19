# System Architecture Documentation

## Overview

The CPU Usage Monitoring System with Predictive Analytics is designed as a modular, scalable solution for monitoring and predicting CPU usage. The system follows a microservices-like architecture where each component can run independently.

## System Components

### 1. Data Collection Layer

**Component**: `cpu_collector.py`

**Purpose**: Continuously collects CPU usage metrics from the system.

**Technology**: 
- `psutil` library for system metrics
- `schedule` library for periodic execution

**Data Collected**:
- Overall CPU usage percentage
- Per-core CPU usage
- CPU count
- Timestamp

**Collection Frequency**: Configurable (default: 5 seconds)

**Output**: Stores data in the database via `database.py`

---

### 2. Data Storage Layer

**Component**: `database.py`

**Purpose**: Manages data persistence and retrieval.

**Technology**:
- SQLAlchemy ORM
- SQLite database (upgradeable to PostgreSQL, InfluxDB, etc.)

**Database Schema**:

#### CPUUsage Table
- `id`: Primary key
- `timestamp`: DateTime of reading
- `cpu_percent`: Overall CPU usage percentage
- `cpu_count`: Number of CPU cores
- `per_cpu_percent`: Average per-core usage

#### Prediction Table
- `id`: Primary key
- `timestamp`: DateTime of prediction
- `predicted_cpu`: Predicted CPU percentage
- `prediction_horizon`: Minutes ahead predicted
- `confidence`: Model confidence score

#### Alert Table
- `id`: Primary key
- `timestamp`: DateTime of alert
- `alert_type`: 1=Warning, 2=Critical
- `cpu_value`: CPU value that triggered alert
- `message`: Alert message
- `resolved`: 0=Active, 1=Resolved

**Operations**:
- Insert CPU readings
- Insert predictions
- Insert alerts
- Query recent data for visualization
- Query historical data for ML training

---

### 3. Machine Learning Layer

**Component**: `ml_predictor.py`

**Purpose**: Predicts future CPU usage based on historical patterns.

**Technology**:
- `scikit-learn` (Random Forest Regressor)
- `pandas` for data manipulation
- `numpy` for numerical operations

**Model Architecture**:

**Algorithm**: Random Forest Regressor
- Ensemble of decision trees
- Handles non-linear relationships
- Provides feature importance

**Feature Engineering**:

1. **Time-based Features**:
   - Hour of day (0-23)
   - Day of week (0-6)
   - Day of month (1-31)
   - Is weekend (0/1)

2. **Lag Features**:
   - CPU usage at t-1, t-2, t-3, t-5, t-10

3. **Rolling Statistics**:
   - Mean over windows: 5, 10, 30 samples
   - Standard deviation over windows: 5, 10, 30 samples
   - Maximum over windows: 5, 10, 30 samples

**Training Process**:
1. Fetch historical data (default: 7 days)
2. Prepare features
3. Split data (80% train, 20% test)
4. Train Random Forest model
5. Evaluate performance (MAE, RMSE, R²)
6. Save model to disk

**Prediction Process**:
1. Load trained model
2. Fetch recent data (last 2 hours)
3. Prepare features for latest timestamp
4. Generate prediction
5. Calculate confidence score
6. Store prediction in database

**Model Persistence**: Pickle format (.pkl file)

---

### 4. Alert System Layer

**Component**: `alert_system.py`

**Purpose**: Monitors CPU usage and predictions, triggers alerts when thresholds are exceeded.

**Technology**:
- `schedule` library for periodic checks
- Database integration for alert storage

**Alert Types**:

1. **Warning Alert** (Type 1):
   - Triggered when CPU ≥ WARNING_THRESHOLD (default: 70%)
   - Triggered when prediction ≥ PREDICTION_THRESHOLD (default: 80%)

2. **Critical Alert** (Type 2):
   - Triggered when CPU ≥ CRITICAL_THRESHOLD (default: 90%)

**Alert Channels**:
- Console output (default: enabled)
- Database storage
- Email (configurable, placeholder implementation)

**Monitoring Frequency**:
- CPU checks: Every 30 seconds
- Prediction checks: Every 60 seconds (configurable)

---

### 5. Web Application Layer

**Component**: `app.py`

**Purpose**: Provides REST API and web dashboard for monitoring.

**Technology**:
- Flask web framework
- Flask-CORS for cross-origin support
- SQLAlchemy for database access

**API Endpoints**:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard HTML page |
| `/api/cpu/current` | GET | Current CPU usage |
| `/api/cpu/history` | GET | Historical CPU data |
| `/api/cpu/predictions` | GET | Recent predictions |
| `/api/cpu/predict` | GET | Make new prediction |
| `/api/alerts` | GET | Active alerts |
| `/api/stats` | GET | System statistics |

**Frontend**:
- HTML5/CSS3 dashboard
- Chart.js for visualizations
- JavaScript for real-time updates
- Responsive design

**Update Intervals**:
- Current CPU: Every 5 seconds
- History chart: Every 30 seconds
- Predictions: Every 60 seconds
- Stats: Every 10 seconds
- Alerts: Every 15 seconds

---

## Data Flow

### Data Collection Flow
```
System CPU → psutil → CPUCollector → Database
```

### Prediction Flow
```
Database (Historical Data) → ML Predictor → Feature Engineering → 
Random Forest Model → Prediction → Database → Dashboard
```

### Alert Flow
```
CPU Data / Predictions → Alert System → Threshold Check → 
Alert Generation → Database → Dashboard / Notifications
```

### Dashboard Flow
```
Browser → Flask API → Database → JSON Response → 
JavaScript → Chart.js → Visualization
```

## System Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     System Boundary                          │
│                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   CPU        │    │   ML         │    │   Alert      │  │
│  │   Collector  │──▶│   Predictor  │──▶│   System     │  │
│  │              │    │              │    │              │  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘  │
│         │                   │                   │          │
│         │                   │                   │          │
│         └───────────────────┼───────────────────┘          │
│                             │                              │
│                             ▼                              │
│                    ┌─────────────────┐                     │
│                    │    Database     │                     │
│                    │    (SQLite)     │                     │
│                    └────────┬────────┘                     │
│                             │                              │
│                             ▼                              │
│                    ┌─────────────────┐                     │
│                    │   Flask Web     │                     │
│                    │   Application   │                     │
│                    └────────┬────────┘                     │
│                             │                              │
│                             ▼                              │
│                    ┌─────────────────┐                     │
│                    │   Web Browser   │                     │
│                    │   Dashboard     │                     │
│                    └─────────────────┘                     │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## Scalability Considerations

### Current Design (Single Machine)
- SQLite database
- Single-threaded data collection
- Local file system for model storage

### Scalability Options

1. **Database Scaling**:
   - Migrate to PostgreSQL for better concurrency
   - Use InfluxDB for time-series optimization
   - Implement database replication

2. **Distributed Collection**:
   - Deploy collectors on multiple machines
   - Use message queue (RabbitMQ, Kafka) for data aggregation
   - Centralized database

3. **Model Serving**:
   - Separate model training service
   - Model versioning
   - A/B testing capabilities

4. **Web Application**:
   - Use Gunicorn/uWSGI for production
   - Load balancing
   - Caching layer (Redis)

5. **Containerization**:
   - Docker containers for each component
   - Kubernetes orchestration
   - Service mesh for communication

## Security Considerations

1. **API Security**:
   - Add authentication/authorization
   - Rate limiting
   - Input validation

2. **Database Security**:
   - Encrypted connections
   - Access control
   - Regular backups

3. **System Access**:
   - Secure file permissions
   - Environment variable for secrets
   - Audit logging

## Performance Optimization

1. **Database**:
   - Indexed timestamp columns
   - Data retention policies
   - Query optimization

2. **ML Model**:
   - Model caching
   - Incremental training
   - Feature selection

3. **Web Application**:
   - Response caching
   - Async operations
   - Connection pooling

## Monitoring and Maintenance

1. **Health Checks**:
   - Component status monitoring
   - Database connectivity
   - Model accuracy tracking

2. **Logging**:
   - Structured logging
   - Log rotation
   - Error tracking

3. **Backup**:
   - Database backups
   - Model versioning
   - Configuration backups

---

This architecture provides a solid foundation that can be extended and scaled based on specific requirements and deployment scenarios.

