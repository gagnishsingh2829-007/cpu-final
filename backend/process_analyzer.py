"""
Process Analyzer Module
Identifies applications that consistently cause high CPU load
and provides remedies to mitigate the issue
"""
import psutil
import pandas as pd
from collections import defaultdict
from datetime import datetime, timedelta
from database import Database
import config
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProcessAnalyzer:
    """Analyzes processes to identify high CPU consumers and suggest remedies"""
    
    def __init__(self):
        self.db = Database()
        self.high_cpu_threshold = 10.0  # Processes using >10% CPU are flagged
        self.consistency_threshold = 0.3  # Process must be high CPU 30% of the time
    
    def collect_process_data(self):
        """Collect current process CPU usage data"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'username']):
                try:
                    pinfo = proc.info
                    # Get CPU percent (non-blocking)
                    cpu_percent = proc.cpu_percent(interval=0.1)
                    
                    if cpu_percent > 0:  # Only store processes using CPU
                        processes.append({
                            'pid': pinfo['pid'],
                            'name': pinfo['name'],
                            'cpu_percent': cpu_percent,
                            'memory_percent': pinfo.get('memory_percent', 0),
                            'username': pinfo.get('username', 'N/A')
                        })
                        
                        # Collect thread data for high CPU processes
                        if cpu_percent > 1.0:  # Only collect threads for processes using >1% CPU
                            try:
                                self.collect_thread_data(proc, cpu_percent)
                            except Exception as e:
                                logger.debug(f"Error collecting threads: {e}")
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # Store top processes in database
            top_processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:20]
            for proc in top_processes:
                self.db.add_process_reading(
                    pid=proc['pid'],
                    process_name=proc['name'],
                    cpu_percent=proc['cpu_percent'],
                    memory_percent=proc.get('memory_percent', 0),
                    username=proc.get('username', 'N/A')
                )
            
            return top_processes
            
        except Exception as e:
            logger.error(f"Error collecting process data: {e}")
            return []
    
    def collect_thread_data(self, process, process_cpu_percent):
        """Collect thread-level CPU usage for a process"""
        try:
            process_name = process.name()
            pid = process.pid
            
            # Get threads for this process
            try:
                threads = process.threads()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                return
            
            if not threads or len(threads) == 0:
                return
            
            # Distribute CPU usage across threads (approximate)
            thread_cpu_avg = process_cpu_percent / max(len(threads), 1)
            
            # Only collect threads if process is using significant CPU
            if process_cpu_percent > 1.0 and thread_cpu_avg > 0.1:
                for thread in threads[:10]:  # Limit to top 10 threads per process
                    thread_id = thread.id
                    self.db.add_thread_reading(
                        pid=pid,
                        process_name=process_name,
                        thread_id=thread_id,
                        cpu_percent=thread_cpu_avg,
                        thread_name=None  # psutil doesn't provide thread names easily
                    )
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
        except Exception as e:
            logger.debug(f"Error collecting thread data for PID {pid}: {e}")
    
    def analyze_high_cpu_processes(self, hours=24):
        """Analyze processes to identify consistently high CPU consumers"""
        try:
            from datetime import timedelta
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            
            # Get all process readings from the last N hours
            from database import ProcessReading
            readings = self.db.session.query(ProcessReading).filter(
                ProcessReading.timestamp >= cutoff
            ).all()
            
            if not readings:
                return []
            
            # Group by process name
            process_stats = defaultdict(lambda: {
                'total_readings': 0,
                'high_cpu_readings': 0,
                'max_cpu': 0,
                'avg_cpu': 0,
                'total_cpu': 0,
                'recent_cpu': 0,
                'memory_avg': 0,
                'total_memory': 0,
                'pids': set()
            })
            
            for reading in readings:
                proc_name = reading.process_name
                stats = process_stats[proc_name]
                
                stats['total_readings'] += 1
                stats['total_cpu'] += reading.cpu_percent
                stats['pids'].add(reading.pid)
                
                if reading.memory_percent:
                    stats['total_memory'] += reading.memory_percent
                
                if reading.cpu_percent > self.high_cpu_threshold:
                    stats['high_cpu_readings'] += 1
                
                if reading.cpu_percent > stats['max_cpu']:
                    stats['max_cpu'] = reading.cpu_percent
                
                # Get most recent CPU for this process
                if reading.timestamp > datetime.utcnow() - timedelta(minutes=5):
                    stats['recent_cpu'] = max(stats['recent_cpu'], reading.cpu_percent)
            
            # Calculate averages and identify problematic processes
            problematic_processes = []
            
            for proc_name, stats in process_stats.items():
                if stats['total_readings'] < 10:  # Need at least 10 readings
                    continue
                
                avg_cpu = stats['total_cpu'] / stats['total_readings']
                high_cpu_ratio = stats['high_cpu_readings'] / stats['total_readings']
                avg_memory = stats['total_memory'] / stats['total_readings'] if stats['total_memory'] > 0 else 0
                
                # Flag if process is consistently high CPU
                if high_cpu_ratio >= self.consistency_threshold or avg_cpu >= self.high_cpu_threshold:
                    problematic_processes.append({
                        'process_name': proc_name,
                        'avg_cpu': avg_cpu,
                        'max_cpu': stats['max_cpu'],
                        'recent_cpu': stats['recent_cpu'],
                        'high_cpu_ratio': high_cpu_ratio,
                        'avg_memory': avg_memory,
                        'instance_count': len(stats['pids']),
                        'severity': self._calculate_severity(avg_cpu, high_cpu_ratio, stats['max_cpu']),
                        'remedies': self._generate_remedies(proc_name, avg_cpu, avg_memory, len(stats['pids']))
                    })
            
            # Sort by severity
            problematic_processes.sort(key=lambda x: x['severity'], reverse=True)
            
            return problematic_processes
            
        except Exception as e:
            logger.error(f"Error analyzing processes: {e}")
            return []
    
    def _calculate_severity(self, avg_cpu, high_cpu_ratio, max_cpu):
        """Calculate severity score (0-100)"""
        # Weighted score based on average CPU, consistency, and peak CPU
        severity = (avg_cpu * 0.4) + (high_cpu_ratio * 30) + (min(max_cpu, 100) * 0.3)
        return min(100, severity)
    
    def _generate_remedies(self, process_name, avg_cpu, avg_memory, instance_count):
        """Generate remedies based on process characteristics"""
        remedies = []
        
        # General remedies
        if avg_cpu > 50:
            remedies.append({
                'type': 'critical',
                'title': 'High CPU Usage Detected',
                'description': f'{process_name} is using {avg_cpu:.1f}% CPU on average.',
                'actions': [
                    'Check if the application is performing a legitimate task',
                    'Consider closing unnecessary instances',
                    'Restart the application to clear potential memory leaks',
                    'Check for updates that might fix performance issues'
                ]
            })
        
        if instance_count > 5:
            remedies.append({
                'type': 'warning',
                'title': 'Multiple Instances Running',
                'description': f'{process_name} has {instance_count} instances running.',
                'actions': [
                    'Close duplicate instances',
                    'Check if multiple instances are necessary',
                    'Review startup programs to prevent auto-launching multiple instances'
                ]
            })
        
        if avg_memory > 50:
            remedies.append({
                'type': 'warning',
                'title': 'High Memory Usage',
                'description': f'{process_name} is using {avg_memory:.1f}% of system memory.',
                'actions': [
                    'Check for memory leaks',
                    'Restart the application',
                    'Consider upgrading system RAM if this is a resource-intensive application'
                ]
            })
        
        # Process-specific remedies
        process_lower = process_name.lower()
        
        if 'chrome' in process_lower or 'chromium' in process_lower:
            remedies.append({
                'type': 'info',
                'title': 'Browser Optimization',
                'description': 'Browser processes can consume significant CPU.',
                'actions': [
                    'Close unused tabs',
                    'Disable unnecessary browser extensions',
                    'Clear browser cache and cookies',
                    'Use browser task manager (Shift+Esc) to identify resource-heavy tabs',
                    'Consider using a lighter browser for basic tasks'
                ]
            })
        
        if 'python' in process_lower:
            remedies.append({
                'type': 'info',
                'title': 'Python Process Optimization',
                'description': 'Python processes may need optimization.',
                'actions': [
                    'Review Python script for inefficient loops or operations',
                    'Check for blocking I/O operations',
                    'Consider using multiprocessing for CPU-intensive tasks',
                    'Profile the code to identify bottlenecks'
                ]
            })
        
        if 'java' in process_lower or 'javaw' in process_lower:
            remedies.append({
                'type': 'info',
                'title': 'Java Application Optimization',
                'description': 'Java applications may need JVM tuning.',
                'actions': [
                    'Check JVM memory settings (heap size)',
                    'Review Java application configuration',
                    'Update Java runtime if outdated',
                    'Check for Java memory leaks'
                ]
            })
        
        if 'node' in process_lower or 'npm' in process_lower:
            remedies.append({
                'type': 'info',
                'title': 'Node.js Process Optimization',
                'description': 'Node.js processes may need optimization.',
                'actions': [
                    'Check for memory leaks in Node.js application',
                    'Review event loop blocking operations',
                    'Consider using worker threads for CPU-intensive tasks',
                    'Update Node.js to latest LTS version'
                ]
            })
        
        if 'code' in process_lower or 'vscode' in process_lower:
            remedies.append({
                'type': 'info',
                'title': 'Code Editor Optimization',
                'description': 'Code editors can be resource-intensive.',
                'actions': [
                    'Disable unnecessary extensions',
                    'Close unused workspace folders',
                    'Reduce file watcher scope',
                    'Check for large files being indexed'
                ]
            })
        
        # Default remedy if no specific ones
        if not remedies:
            remedies.append({
                'type': 'info',
                'title': 'General Optimization',
                'description': f'{process_name} is consuming significant CPU resources.',
                'actions': [
                    'Check application settings for performance options',
                    'Update the application to latest version',
                    'Restart the application',
                    'Check system resources and consider upgrading hardware if needed',
                    'Review if the application is necessary to run continuously'
                ]
            })
        
        return remedies
    
    def get_current_top_processes(self, limit=10):
        """Get current top CPU-consuming processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'username']):
                try:
                    pinfo = proc.info
                    cpu_percent = proc.cpu_percent(interval=0.1)
                    if cpu_percent > 0:
                        processes.append({
                            'pid': pinfo['pid'],
                            'name': pinfo['name'],
                            'cpu_percent': cpu_percent,
                            'memory_percent': pinfo.get('memory_percent', 0),
                            'username': pinfo.get('username', 'N/A')
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # Sort by CPU and return top N
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            return processes[:limit]
            
        except Exception as e:
            logger.error(f"Error getting top processes: {e}")
            return []

if __name__ == "__main__":
    analyzer = ProcessAnalyzer()
    
    # Collect current data
    print("Collecting process data...")
    processes = analyzer.collect_process_data()
    print(f"Collected data for {len(processes)} processes")
    
    # Analyze
    print("\nAnalyzing high CPU processes...")
    problematic = analyzer.analyze_high_cpu_processes(hours=24)
    
    if problematic:
        print(f"\nFound {len(problematic)} problematic processes:")
        for proc in problematic[:5]:
            print(f"\n{proc['process_name']}:")
            print(f"  Average CPU: {proc['avg_cpu']:.1f}%")
            print(f"  Max CPU: {proc['max_cpu']:.1f}%")
            print(f"  Severity: {proc['severity']:.1f}/100")
            print(f"  Remedies: {len(proc['remedies'])} suggestions")
    else:
        print("No consistently high CPU processes found.")

