"""
Process Monitoring Module
Tracks individual process CPU usage to identify high-load applications
"""
import psutil
import time
from database import Database
import config
import logging
from datetime import datetime, timedelta

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProcessMonitor:
    """Monitors individual process CPU usage"""
    
    def __init__(self):
        self.db = Database()
    
    def collect_process_data(self):
        """Collect CPU usage data for all running processes"""
        try:
            processes = []
            current_time = datetime.utcnow()
            
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'username']):
                try:
                    proc_info = proc.info
                    # Get CPU percent (non-blocking)
                    cpu_percent = proc.cpu_percent(interval=0.1)
                    
                    if cpu_percent > 0:  # Only track processes using CPU
                        processes.append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'cpu_percent': cpu_percent,
                            'memory_percent': proc_info.get('memory_percent', 0),
                            'username': proc_info.get('username', 'N/A'),
                            'timestamp': current_time
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    # Process may have terminated or access denied
                    continue
            
            # Store in database
            for proc in processes:
                self.db.add_process_reading(
                    pid=proc['pid'],
                    process_name=proc['name'],
                    cpu_percent=proc['cpu_percent'],
                    memory_percent=proc['memory_percent'],
                    username=proc['username']
                )
            
            logger.debug(f"Collected data for {len(processes)} processes")
            return processes
            
        except Exception as e:
            logger.error(f"Error collecting process data: {e}")
            return []
    
    def get_top_processes(self, limit=10, hours=1):
        """Get top CPU consuming processes in the last N hours"""
        try:
            from datetime import timedelta
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            
            # Get all process readings in the time window
            readings = self.db.get_process_readings_since(cutoff)
            
            if not readings:
                return []
            
            # Group by process name and calculate averages
            process_stats = {}
            for reading in readings:
                name = reading.process_name
                if name not in process_stats:
                    process_stats[name] = {
                        'name': name,
                        'cpu_sum': 0,
                        'count': 0,
                        'max_cpu': 0,
                        'memory_avg': 0,
                        'memory_sum': 0,
                        'last_seen': reading.timestamp,
                        'pid': reading.pid
                    }
                
                process_stats[name]['cpu_sum'] += reading.cpu_percent
                process_stats[name]['count'] += 1
                process_stats[name]['max_cpu'] = max(process_stats[name]['max_cpu'], reading.cpu_percent)
                process_stats[name]['memory_sum'] += reading.memory_percent
                if reading.timestamp > process_stats[name]['last_seen']:
                    process_stats[name]['last_seen'] = reading.timestamp
                    process_stats[name]['pid'] = reading.pid
            
            # Calculate averages and create list
            top_processes = []
            for name, stats in process_stats.items():
                if stats['count'] > 0:
                    top_processes.append({
                        'name': name,
                        'avg_cpu': stats['cpu_sum'] / stats['count'],
                        'max_cpu': stats['max_cpu'],
                        'avg_memory': stats['memory_sum'] / stats['count'],
                        'sample_count': stats['count'],
                        'last_seen': stats['last_seen'].isoformat(),
                        'pid': stats['pid']
                    })
            
            # Sort by average CPU and return top N
            top_processes.sort(key=lambda x: x['avg_cpu'], reverse=True)
            return top_processes[:limit]
            
        except Exception as e:
            logger.error(f"Error getting top processes: {e}")
            return []
    
    def identify_high_load_processes(self, threshold=10.0, hours=1, min_samples=5):
        """Identify processes that consistently use high CPU"""
        try:
            top_processes = self.get_top_processes(limit=50, hours=hours)
            
            high_load = []
            for proc in top_processes:
                # Check if process consistently exceeds threshold
                if proc['avg_cpu'] >= threshold and proc['sample_count'] >= min_samples:
                    high_load.append({
                        'process_name': proc['name'],
                        'avg_cpu': proc['avg_cpu'],
                        'max_cpu': proc['max_cpu'],
                        'avg_memory': proc['avg_memory'],
                        'sample_count': proc['sample_count'],
                        'severity': self._calculate_severity(proc['avg_cpu']),
                        'remedies': self._get_remedies(proc['name'], proc['avg_cpu'])
                    })
            
            return high_load
            
        except Exception as e:
            logger.error(f"Error identifying high load processes: {e}")
            return []
    
    def _calculate_severity(self, avg_cpu):
        """Calculate severity level based on CPU usage"""
        if avg_cpu >= 50:
            return 'critical'
        elif avg_cpu >= 30:
            return 'high'
        elif avg_cpu >= 15:
            return 'medium'
        else:
            return 'low'
    
    def _get_remedies(self, process_name, cpu_usage):
        """Get remedies/recommendations for high CPU processes"""
        remedies = []
        
        # General remedies
        remedies.append({
            'type': 'general',
            'title': 'Check Process Details',
            'description': f'Investigate why {process_name} is using {cpu_usage:.1f}% CPU. Check if it\'s performing expected tasks.',
            'action': 'Review process logs and activity'
        })
        
        # CPU-specific remedies
        if cpu_usage >= 50:
            remedies.append({
                'type': 'critical',
                'title': 'Immediate Action Required',
                'description': 'Process is using critical CPU resources. Consider terminating if not essential.',
                'action': 'Terminate process or restart the application'
            })
        
        if cpu_usage >= 30:
            remedies.append({
                'type': 'optimization',
                'title': 'Optimize Process',
                'description': 'High CPU usage detected. Check for:',
                'action': '1. Update the application\n2. Check for memory leaks\n3. Reduce workload or schedule tasks'
            })
        
        # Process-specific remedies
        process_lower = process_name.lower()
        
        if 'chrome' in process_lower or 'firefox' in process_lower or 'edge' in process_lower:
            remedies.append({
                'type': 'browser',
                'title': 'Browser Optimization',
                'description': 'Browser processes often use high CPU due to:',
                'action': '1. Close unnecessary tabs\n2. Disable extensions\n3. Clear browser cache\n4. Update browser'
            })
        
        if 'python' in process_lower:
            remedies.append({
                'type': 'python',
                'title': 'Python Process Optimization',
                'description': 'Python process using high CPU:',
                'action': '1. Check for infinite loops\n2. Optimize code performance\n3. Use profiling tools\n4. Consider multiprocessing'
            })
        
        if 'java' in process_lower:
            remedies.append({
                'type': 'java',
                'title': 'Java Process Optimization',
                'description': 'Java process optimization:',
                'action': '1. Check JVM memory settings\n2. Review garbage collection\n3. Optimize code\n4. Update JVM'
            })
        
        if 'node' in process_lower or 'npm' in process_lower:
            remedies.append({
                'type': 'node',
                'title': 'Node.js Optimization',
                'description': 'Node.js process optimization:',
                'action': '1. Check for memory leaks\n2. Use clustering for CPU-intensive tasks\n3. Optimize async operations\n4. Update Node.js'
            })
        
        # Memory-related remedies
        remedies.append({
            'type': 'system',
            'title': 'System-Level Actions',
            'description': 'General system optimization:',
            'action': '1. Close unnecessary applications\n2. Restart the system\n3. Check for malware\n4. Update system drivers'
        })
        
        return remedies

if __name__ == "__main__":
    monitor = ProcessMonitor()
    processes = monitor.collect_process_data()
    print(f"Collected data for {len(processes)} processes")
    
    high_load = monitor.identify_high_load_processes(threshold=10.0)
    print(f"\nHigh load processes: {len(high_load)}")
    for proc in high_load[:5]:
        print(f"  {proc['process_name']}: {proc['avg_cpu']:.1f}% CPU")

