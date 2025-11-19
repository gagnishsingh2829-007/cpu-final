"""
Flask Web Application for CPU Monitoring Dashboard
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from database import Database
from ml_predictor import CpuPredictor
from datetime import datetime, timedelta
import config
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

import os

# Get the backend directory and project root
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(backend_dir)

# Set template and static folders to frontend directory
template_dir = os.path.join(project_root, 'frontend', 'templates')
static_dir = os.path.join(project_root, 'frontend', 'static')

# Verify paths exist
if not os.path.exists(template_dir):
    logger.warning(f"Template directory not found: {template_dir}")
if not os.path.exists(static_dir):
    logger.warning(f"Static directory not found: {static_dir}")

app = Flask(__name__, 
            template_folder=template_dir, 
            static_folder=static_dir,
            static_url_path='/static')
CORS(app)

db = Database()
predictor = CpuPredictor()
predictor.load_model()

# Pre-load model and cache initial data for faster first prediction
try:
    # Trigger initial cache load
    _ = predictor._get_cached_recent_data()
except:
    pass

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/cpu/current')
def get_current_cpu():
    """Get current CPU usage"""
    try:
        recent_data = db.get_recent_cpu_data(hours=1)
        if not recent_data:
            return jsonify({'error': 'No data available'}), 404
        
        latest = recent_data[-1]
        return jsonify({
            'cpu_percent': latest.cpu_percent,
            'cpu_count': latest.cpu_count,
            'timestamp': latest.timestamp.isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting current CPU: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu/history')
def get_cpu_history():
    """Get CPU usage history"""
    try:
        hours = int(request.args.get('hours', 24))
        data = db.get_recent_cpu_data(hours=hours)
        
        result = [{
            'timestamp': d.timestamp.isoformat(),
            'cpu_percent': d.cpu_percent,
            'cpu_count': d.cpu_count
        } for d in data]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting CPU history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu/predictions')
def get_predictions():
    """Get recent predictions"""
    try:
        predictions = db.get_recent_predictions(limit=50)
        result = [{
            'timestamp': p.timestamp.isoformat(),
            'predicted_cpu': p.predicted_cpu,
            'horizon_minutes': p.prediction_horizon,
            'confidence': p.confidence
        } for p in predictions]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting predictions: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu/predict')
def predict_cpu():
    """Make a new prediction"""
    try:
        horizon = int(request.args.get('horizon', config.PREDICTION_HORIZON_MINUTES))
        result = predictor.predict(horizon_minutes=horizon)
        
        if result:
            return jsonify({
                'predicted_cpu': result['predicted_cpu'],
                'horizon_minutes': result['horizon_minutes'],
                'confidence': result['confidence'],
                'timestamp': result['timestamp'].isoformat()
            })
        else:
            return jsonify({'error': 'Prediction failed'}), 500
    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts')
def get_alerts():
    """Get active alerts"""
    try:
        alerts = db.get_active_alerts()
        result = [{
            'id': a.id,
            'timestamp': a.timestamp.isoformat(),
            'alert_type': a.alert_type,
            'cpu_value': a.cpu_value,
            'message': a.message
        } for a in alerts]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    try:
        # Get data for last 24 hours
        data = db.get_recent_cpu_data(hours=24)
        
        if not data:
            return jsonify({'error': 'No data available'}), 404
        
        cpu_values = [d.cpu_percent for d in data]
        
        stats = {
            'current': cpu_values[-1] if cpu_values else 0,
            'average': sum(cpu_values) / len(cpu_values) if cpu_values else 0,
            'min': min(cpu_values) if cpu_values else 0,
            'max': max(cpu_values) if cpu_values else 0,
            'samples': len(cpu_values)
        }
        
        # Get latest prediction
        predictions = db.get_recent_predictions(limit=1)
        if predictions:
            stats['predicted'] = predictions[0].predicted_cpu
            stats['prediction_confidence'] = predictions[0].confidence
        
        # Get active alerts count
        alerts = db.get_active_alerts()
        stats['active_alerts'] = len(alerts)
        
        # Get anomaly statistics
        from anomaly_detector import AnomalyDetector
        detector = AnomalyDetector()
        anomaly_stats = detector.get_anomaly_statistics(hours=24)
        stats['anomalies_24h'] = anomaly_stats['total']
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/anomalies')
def get_anomalies():
    """Get recent anomalies"""
    try:
        limit = int(request.args.get('limit', 50))
        anomalies = db.get_recent_anomalies(limit=limit)
        result = [{
            'id': a.id,
            'timestamp': a.timestamp.isoformat(),
            'cpu_value': a.cpu_value,
            'anomaly_type': a.anomaly_type,
            'severity': a.severity,
            'previous_value': a.previous_value,
            'change_percent': a.change_percent,
            'z_score': a.z_score,
            'message': a.message
        } for a in anomalies]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting anomalies: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/anomalies/stats')
def get_anomaly_stats():
    """Get anomaly statistics"""
    try:
        from anomaly_detector import AnomalyDetector
        detector = AnomalyDetector()
        hours = int(request.args.get('hours', 24))
        stats = detector.get_anomaly_statistics(hours=hours)
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error getting anomaly stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/processes/top')
def get_top_processes():
    """Get current top CPU consuming processes"""
    try:
        from process_analyzer import ProcessAnalyzer
        analyzer = ProcessAnalyzer()
        limit = int(request.args.get('limit', 10))
        
        top_processes = analyzer.get_current_top_processes(limit=limit)
        return jsonify(top_processes)
    except Exception as e:
        logger.error(f"Error getting top processes: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/processes/high-load')
def get_high_load_processes():
    """Get processes that consistently cause high CPU load with remedies"""
    try:
        from process_analyzer import ProcessAnalyzer
        analyzer = ProcessAnalyzer()
        hours = int(request.args.get('hours', 24))
        
        high_load_processes = analyzer.analyze_high_cpu_processes(hours=hours)
        return jsonify(high_load_processes)
    except Exception as e:
        logger.error(f"Error getting high load processes: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/processes/analyze')
def analyze_processes():
    """Analyze and get recommendations for high CPU processes"""
    try:
        from process_analyzer import ProcessAnalyzer
        analyzer = ProcessAnalyzer()
        hours = int(request.args.get('hours', 24))
        
        # Get current top processes
        current_top = analyzer.get_current_top_processes(limit=20)
        
        # Analyze historical data
        problematic = analyzer.analyze_high_cpu_processes(hours=hours)
        
        return jsonify({
            'current_top': current_top,
            'problematic_processes': problematic,
            'analysis_period_hours': hours
        })
    except Exception as e:
        logger.error(f"Error analyzing processes: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu/cores')
def get_core_utilization():
    """Get per-core CPU utilization"""
    try:
        cores_data = db.get_latest_core_data()
        if not cores_data:
            return jsonify({'error': 'No core data available'}), 404
        
        result = [{
            'core': core.core_number,
            'cpu_percent': core.cpu_percent,
            'timestamp': core.timestamp.isoformat()
        } for core in cores_data]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting core utilization: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu/cores/history')
def get_core_history():
    """Get per-core CPU history"""
    try:
        hours = int(request.args.get('hours', 1))
        data = db.get_recent_core_data(hours=hours)
        
        # Group by core
        cores_dict = {}
        for d in data:
            core_num = d.core_number
            if core_num not in cores_dict:
                cores_dict[core_num] = []
            cores_dict[core_num].append({
                'timestamp': d.timestamp.isoformat(),
                'cpu_percent': d.cpu_percent
            })
        
        result = [{'core': k, 'data': v} for k, v in sorted(cores_dict.items())]
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting core history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/threads/top')
def get_top_threads():
    """Get top CPU-consuming threads"""
    try:
        limit = int(request.args.get('limit', 20))
        threads = db.get_top_threads(limit=limit)
        
        result = [{
            'pid': t.pid,
            'process_name': t.process_name,
            'thread_id': t.thread_id,
            'cpu_percent': t.cpu_percent,
            'thread_name': t.thread_name,
            'timestamp': t.timestamp.isoformat()
        } for t in threads]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting top threads: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/threads/process/<int:pid>')
def get_process_threads(pid):
    """Get threads for a specific process"""
    try:
        limit = int(request.args.get('limit', 50))
        threads = db.get_threads_by_pid(pid, limit=limit)
        
        result = [{
            'thread_id': t.thread_id,
            'cpu_percent': t.cpu_percent,
            'thread_name': t.thread_name,
            'timestamp': t.timestamp.isoformat()
        } for t in threads]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting process threads: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/memory/current')
def get_current_memory():
    """Get current memory usage"""
    try:
        mem = db.get_latest_memory()
        if not mem:
            return jsonify({'error': 'No memory data available'}), 404
        
        return jsonify({
            'total': mem.total,
            'available': mem.available,
            'used': mem.used,
            'free': mem.free,
            'percent': mem.percent,
            'cached': mem.cached,
            'buffers': mem.buffers,
            'timestamp': mem.timestamp.isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting current memory: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/memory/history')
def get_memory_history():
    """Get memory usage history"""
    try:
        hours = int(request.args.get('hours', 24))
        data = db.get_recent_memory_data(hours=hours)
        
        result = [{
            'timestamp': d.timestamp.isoformat(),
            'total': d.total,
            'used': d.used,
            'available': d.available,
            'free': d.free,
            'percent': d.percent,
            'cached': d.cached,
            'buffers': d.buffers
        } for d in data]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting memory history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/gpu/current')
def get_current_gpu():
    """Get current GPU usage"""
    try:
        gpu_id = int(request.args.get('gpu_id', 0))
        gpu = db.get_latest_gpu(gpu_id=gpu_id)
        if not gpu:
            return jsonify({'error': 'No GPU data available'}), 404
        
        return jsonify({
            'gpu_id': gpu.gpu_id,
            'gpu_name': gpu.gpu_name,
            'utilization_percent': gpu.utilization_percent,
            'memory_used': gpu.memory_used,
            'memory_total': gpu.memory_total,
            'memory_percent': gpu.memory_percent,
            'temperature': gpu.temperature,
            'power_draw': gpu.power_draw,
            'timestamp': gpu.timestamp.isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting current GPU: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/gpu/history')
def get_gpu_history():
    """Get GPU usage history"""
    try:
        hours = int(request.args.get('hours', 24))
        gpu_id = int(request.args.get('gpu_id', 0))
        data = db.get_recent_gpu_data(hours=hours, gpu_id=gpu_id)
        
        result = [{
            'timestamp': d.timestamp.isoformat(),
            'gpu_id': d.gpu_id,
            'gpu_name': d.gpu_name,
            'utilization_percent': d.utilization_percent,
            'memory_used': d.memory_used,
            'memory_total': d.memory_total,
            'memory_percent': d.memory_percent,
            'temperature': d.temperature,
            'power_draw': d.power_draw
        } for d in data]
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting GPU history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/gpu/list')
def get_gpu_list():
    """Get list of available GPUs"""
    try:
        gpus = db.get_all_gpus()
        result = []
        for gpu_id_tuple in gpus:
            gpu_id = gpu_id_tuple[0] if isinstance(gpu_id_tuple, tuple) else gpu_id_tuple
            gpu = db.get_latest_gpu(gpu_id=gpu_id)
            if gpu:
                result.append({
                    'gpu_id': gpu.gpu_id,
                    'gpu_name': gpu.gpu_name
                })
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting GPU list: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logger.info(f"Starting Flask app on {config.FLASK_HOST}:{config.FLASK_PORT}")
    app.run(host=config.FLASK_HOST, port=config.FLASK_PORT, debug=config.FLASK_DEBUG)

