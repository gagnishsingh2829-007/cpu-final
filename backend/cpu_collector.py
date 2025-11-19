"""
CPU Data Collection Module
Continuously collects CPU usage data at regular intervals
"""
import psutil
import time
import schedule
from database import Database
import config
import logging

# Try to import GPU monitoring libraries (optional)
GPU_AVAILABLE = False
try:
    import GPUtil
    GPU_AVAILABLE = True
except ImportError:
    try:
        import pynvml
        try:
            pynvml.nvmlInit()
            GPU_AVAILABLE = True
        except:
            GPU_AVAILABLE = False
    except ImportError:
        GPU_AVAILABLE = False

# Import process analyzer if enabled
if config.PROCESS_MONITORING_ENABLED:
    try:
        from process_analyzer import ProcessAnalyzer
    except ImportError:
        ProcessAnalyzer = None

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CPUCollector:
    """Collects CPU usage data and stores it in the database"""
    
    def __init__(self):
        self.db = Database()
        self.running = False
        # Initialize process analyzer if enabled
        if config.PROCESS_MONITORING_ENABLED and ProcessAnalyzer:
            self.process_analyzer = ProcessAnalyzer()
        else:
            self.process_analyzer = None
        # Initialize CPU measurement for non-blocking reads
        # First call to cpu_percent() with interval=None requires a previous call
        psutil.cpu_percent(interval=0.1)  # Quick initialization
    
    def collect_cpu_data(self):
        """Collect current CPU usage data"""
        try:
            # Use non-blocking measurement for more accurate real-time data
            # interval=None gives immediate reading (non-blocking)
            cpu_percent = psutil.cpu_percent(interval=None)
            
            # Get per-CPU usage (non-blocking)
            per_cpu = psutil.cpu_percent(interval=None, percpu=True)
            per_cpu_avg = sum(per_cpu) / len(per_cpu) if per_cpu else cpu_percent
            
            # Get CPU count
            cpu_count = psutil.cpu_count()
            
            # Store overall CPU reading in database
            self.db.add_cpu_reading(
                cpu_percent=cpu_percent,
                cpu_count=cpu_count,
                per_cpu_percent=per_cpu_avg
            )
            
            # Store per-core data
            for core_num, core_percent in enumerate(per_cpu):
                self.db.add_core_reading(
                    core_number=core_num,
                    cpu_percent=core_percent
                )
            
            logger.info(f"Collected CPU data: {cpu_percent:.2f}% ({cpu_count} cores)")
            
            return {
                'cpu_percent': cpu_percent,
                'cpu_count': cpu_count,
                'per_cpu_avg': per_cpu_avg,
                'per_cpu': per_cpu
            }
        except Exception as e:
            logger.error(f"Error collecting CPU data: {e}")
            return None
    
    def collect_memory_data(self):
        """Collect RAM/memory usage data"""
        try:
            mem = psutil.virtual_memory()
            
            # Store in database
            self.db.add_memory_reading(
                total=mem.total,
                available=mem.available,
                used=mem.used,
                percent=mem.percent,
                free=mem.free,
                cached=getattr(mem, 'cached', None),
                buffers=getattr(mem, 'buffers', None)
            )
            
            logger.debug(f"Collected memory data: {mem.percent:.2f}%")
            return {
                'total': mem.total,
                'available': mem.available,
                'used': mem.used,
                'percent': mem.percent,
                'free': mem.free
            }
        except Exception as e:
            logger.error(f"Error collecting memory data: {e}")
            return None
    
    def collect_gpu_data(self):
        """Collect GPU usage data"""
        if not GPU_AVAILABLE:
            return None
        
        try:
            gpus = []
            
            # Try GPUtil first (works with NVIDIA GPUs)
            try:
                import GPUtil
                gpu_list = GPUtil.getGPUs()
                for gpu in gpu_list:
                    self.db.add_gpu_reading(
                        gpu_id=gpu.id,
                        gpu_name=gpu.name,
                        utilization_percent=gpu.load * 100,
                        memory_used=gpu.memoryUsed,
                        memory_total=gpu.memoryTotal,
                        memory_percent=(gpu.memoryUsed / gpu.memoryTotal) * 100 if gpu.memoryTotal > 0 else 0,
                        temperature=gpu.temperature,
                        power_draw=None  # GPUtil doesn't provide power draw
                    )
                    gpus.append({
                        'id': gpu.id,
                        'name': gpu.name,
                        'utilization': gpu.load * 100,
                        'memory_used': gpu.memoryUsed,
                        'memory_total': gpu.memoryTotal
                    })
            except (ImportError, Exception) as e:
                logger.debug(f"GPUtil failed: {e}")
                # Try pynvml as fallback
                try:
                    import pynvml
                    device_count = pynvml.nvmlDeviceGetCount()
                    for i in range(device_count):
                        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                        name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
                        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                        mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                        
                        try:
                            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                        except:
                            temp = None
                        
                        try:
                            power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0  # Convert mW to W
                        except:
                            power = None
                        
                        self.db.add_gpu_reading(
                            gpu_id=i,
                            gpu_name=name,
                            utilization_percent=util.gpu,
                            memory_used=mem_info.used / (1024 * 1024),  # Convert to MB
                            memory_total=mem_info.total / (1024 * 1024),
                            memory_percent=(mem_info.used / mem_info.total) * 100 if mem_info.total > 0 else 0,
                            temperature=temp,
                            power_draw=power
                        )
                        gpus.append({
                            'id': i,
                            'name': name,
                            'utilization': util.gpu,
                            'memory_used': mem_info.used / (1024 * 1024),
                            'memory_total': mem_info.total / (1024 * 1024)
                        })
                except Exception as e:
                    logger.debug(f"GPU monitoring not available: {e}")
                    return None
            
            if gpus:
                logger.debug(f"Collected GPU data for {len(gpus)} GPU(s)")
            return gpus
            
        except Exception as e:
            logger.debug(f"Error collecting GPU data: {e}")
            return None
    
    def start(self):
        """Start the CPU data collection service"""
        logger.info("Starting CPU data collector...")
        logger.info(f"Collection interval: {config.COLLECTION_INTERVAL} seconds")
        
        # Schedule data collection
        schedule.every(config.COLLECTION_INTERVAL).seconds.do(self.collect_cpu_data)
        
        # Schedule process monitoring if enabled
        if self.process_analyzer and config.PROCESS_MONITORING_ENABLED:
            schedule.every(config.PROCESS_COLLECTION_INTERVAL).seconds.do(self.collect_process_data)
        
        # Schedule memory collection
        schedule.every(config.COLLECTION_INTERVAL).seconds.do(self.collect_memory_data)
        
        # Schedule GPU collection if available
        if GPU_AVAILABLE:
            schedule.every(config.COLLECTION_INTERVAL * 2).seconds.do(self.collect_gpu_data)  # Less frequent
        
        self.running = True
        
        # Initial collection
        self.collect_cpu_data()
        self.collect_memory_data()
        if GPU_AVAILABLE:
            self.collect_gpu_data()
        if self.process_analyzer and config.PROCESS_MONITORING_ENABLED:
            self.collect_process_data()
        
        # Run scheduler
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def collect_process_data(self):
        """Collect process-level CPU data"""
        if self.process_analyzer:
            try:
                self.process_analyzer.collect_process_data()
            except Exception as e:
                logger.error(f"Error collecting process data: {e}")
    
    def stop(self):
        """Stop the CPU data collection service"""
        logger.info("Stopping CPU data collector...")
        self.running = False
        self.db.close()

if __name__ == "__main__":
    collector = CPUCollector()
    try:
        collector.start()
    except KeyboardInterrupt:
        collector.stop()

