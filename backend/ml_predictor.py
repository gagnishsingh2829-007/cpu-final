"""
Machine Learning Module for CPU Usage Prediction
Uses historical data to predict future CPU usage
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import os
from datetime import datetime, timedelta
from database import Database
import config
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CpuPredictor:
    """Machine Learning model for CPU usage prediction"""
    
    def __init__(self):
        self.model = None
        self.db = Database()
        self.model_path = config.MODEL_PATH
        
        # Cache for faster predictions
        self._recent_data_cache = None
        self._cache_timestamp = None
        self._cache_ttl = 5  # Cache for 5 seconds
        self._feature_cache = None
        
        # Create models directory if it doesn't exist
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
    
    def prepare_features(self, df, use_cache=True):
        """Prepare features from time series data - optimized for speed"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Time-based features (fast)
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['day_of_month'] = df['timestamp'].dt.day
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['minute'] = df['timestamp'].dt.minute
        
        # Optimized lag features (only most important ones)
        df['cpu_lag_1'] = df['cpu_percent'].shift(1)
        df['cpu_lag_2'] = df['cpu_percent'].shift(2)
        df['cpu_lag_5'] = df['cpu_percent'].shift(5)
        
        # Trend features (momentum and direction)
        df['cpu_change'] = df['cpu_percent'].diff()
        df['cpu_change_2'] = df['cpu_percent'].diff(2)
        df['cpu_momentum'] = df['cpu_change'].rolling(window=3, min_periods=1).mean()
        
        # Optimized rolling statistics (smaller windows for speed)
        for window in [5, 10, 15]:
            df[f'cpu_mean_{window}'] = df['cpu_percent'].rolling(window=window, min_periods=1).mean()
            df[f'cpu_std_{window}'] = df['cpu_percent'].rolling(window=window, min_periods=1).std()
        
        # Recent trend indicators
        df['cpu_trend'] = (df['cpu_percent'] - df['cpu_mean_10']) / (df['cpu_std_10'] + 0.1)
        df['cpu_volatility'] = df['cpu_std_10']
        
        # Fill NaN values efficiently (forward fill for lag features)
        df = df.ffill().bfill()
        
        # Select optimized feature columns
        feature_cols = [
            'hour', 'day_of_week', 'is_weekend', 'minute',
            'cpu_lag_1', 'cpu_lag_2', 'cpu_lag_5',
            'cpu_change', 'cpu_change_2', 'cpu_momentum',
            'cpu_mean_5', 'cpu_mean_10', 'cpu_mean_15',
            'cpu_std_5', 'cpu_std_10', 'cpu_std_15',
            'cpu_trend', 'cpu_volatility'
        ]
        
        return df[feature_cols], df['cpu_percent']
    
    def train(self, retrain=False):
        """Train the ML model on historical data"""
        logger.info("Training CPU prediction model...")
        
        # Check if model exists and retrain flag
        if os.path.exists(self.model_path) and not retrain:
            logger.info(f"Loading existing model from {self.model_path}")
            self.load_model()
            return
        
        # Get training data
        logger.info(f"Fetching training data (last {config.TRAINING_WINDOW_DAYS} days)...")
        data = self.db.get_cpu_data_for_training(days=config.TRAINING_WINDOW_DAYS)
        
        if len(data) < 100:
            logger.warning(f"Insufficient data for training ({len(data)} samples). Need at least 100 samples.")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'timestamp': d.timestamp,
            'cpu_percent': d.cpu_percent
        } for d in data])
        
        logger.info(f"Training on {len(df)} samples")
        
        # Prepare features
        X, y = self.prepare_features(df)
        
        if len(X) == 0:
            logger.error("No features prepared. Cannot train model.")
            return
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=False
        )
        
        # Train optimized model for speed and accuracy
        logger.info("Training optimized Random Forest model...")
        self.model = RandomForestRegressor(
            n_estimators=50,  # Reduced for faster training and prediction
            max_depth=12,  # Increased for better accuracy
            min_samples_split=4,
            min_samples_leaf=2,
            max_features='sqrt',  # Faster with sqrt features
            random_state=42,
            n_jobs=-1,  # Use all CPU cores
            warm_start=False,
            verbose=0
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        logger.info(f"Model Performance:")
        logger.info(f"  MAE: {mae:.2f}%")
        logger.info(f"  RMSE: {rmse:.2f}%")
        logger.info(f"  R² Score: {r2:.4f}")
        
        # Save model
        self.save_model()
        logger.info(f"Model saved to {self.model_path}")
    
    def _get_cached_recent_data(self):
        """Get recent data with caching for faster predictions"""
        now = datetime.utcnow()
        
        # Check cache validity
        if (self._recent_data_cache is not None and 
            self._cache_timestamp is not None and
            (now - self._cache_timestamp).total_seconds() < self._cache_ttl):
            return self._recent_data_cache
        
        # Fetch fresh data
        recent_data = self.db.get_recent_cpu_data(hours=1)  # Reduced from 2 hours for speed
        
        # Update cache
        self._recent_data_cache = recent_data
        self._cache_timestamp = now
        
        return recent_data
    
    def predict(self, horizon_minutes=None):
        """Predict CPU usage for the next N minutes - optimized for speed"""
        if self.model is None:
            logger.warning("Model not loaded. Training model first...")
            self.train()
        
        if self.model is None:
            logger.error("Failed to load or train model.")
            return None
        
        horizon_minutes = horizon_minutes or config.PREDICTION_HORIZON_MINUTES
        
        # Use cached data for faster predictions
        recent_data = self._get_cached_recent_data()
        
        if len(recent_data) < 20:  # Reduced minimum requirement
            logger.warning("Insufficient recent data for prediction")
            return None
        
        # Convert to DataFrame (optimized)
        df = pd.DataFrame([{
            'timestamp': d.timestamp,
            'cpu_percent': d.cpu_percent
        } for d in recent_data], copy=False)
        
        # Prepare features (optimized)
        X, y = self.prepare_features(df)
        
        if len(X) == 0:
            logger.error("Could not prepare features for prediction")
            return None
        
        # Get the most recent feature vector
        X_recent = X.iloc[-1:].values
        
        # Fast prediction
        prediction = self.model.predict(X_recent)[0]
        
        # Improved confidence calculation
        current_cpu = df['cpu_percent'].iloc[-1]
        recent_std = df['cpu_percent'].tail(10).std()
        recent_mean = df['cpu_percent'].tail(10).mean()
        
        # Confidence based on prediction stability and recent variance
        prediction_error = abs(prediction - current_cpu)
        variance_factor = min(1.0, recent_std / (recent_mean + 1))
        confidence = max(50, min(95, 100 - (prediction_error * 2) - (variance_factor * 20)))
        
        # Store prediction (async would be better, but keeping sync for now)
        try:
            self.db.add_prediction(
                predicted_cpu=prediction,
                prediction_horizon=horizon_minutes,
                confidence=confidence
            )
        except Exception as e:
            logger.warning(f"Could not store prediction: {e}")
        
        logger.debug(f"Predicted CPU usage in {horizon_minutes} minutes: {prediction:.2f}% (confidence: {confidence:.2f}%)")
        
        return {
            'predicted_cpu': float(prediction),
            'horizon_minutes': horizon_minutes,
            'confidence': float(confidence),
            'timestamp': datetime.utcnow()
        }
    
    def save_model(self):
        """Save the trained model to disk"""
        if self.model is None:
            logger.error("No model to save")
            return
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load_model(self):
        """Load the trained model from disk - optimized"""
        if not os.path.exists(self.model_path):
            logger.warning(f"Model file not found: {self.model_path}")
            return
        
        try:
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            logger.info("Model loaded successfully")
            
            # Pre-warm the model with a dummy prediction for faster subsequent predictions
            try:
                dummy_features = np.zeros((1, 18))  # 18 features
                _ = self.model.predict(dummy_features)
            except:
                pass  # Ignore pre-warm errors
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None

if __name__ == "__main__":
    predictor = CpuPredictor()
    predictor.train(retrain=True)
    result = predictor.predict()
    if result:
        print(f"Prediction: {result['predicted_cpu']:.2f}% in {result['horizon_minutes']} minutes")

