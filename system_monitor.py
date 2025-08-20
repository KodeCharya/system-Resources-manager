import psutil
import time
from datetime import datetime
from typing import Dict, List, Tuple

class SystemMonitor:
    """Core system monitoring class using psutil"""
    
    def __init__(self):
        self.start_time = time.time()
        
    def get_cpu_usage(self) -> float:
        """Get current CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_memory_usage(self) -> Dict[str, float]:
        """Get memory usage statistics"""
        memory = psutil.virtual_memory()
        return {
            'total': memory.total / (1024**3),  # GB
            'available': memory.available / (1024**3),  # GB
            'used': memory.used / (1024**3),  # GB
            'percentage': memory.percent
        }
    
    def get_disk_usage(self) -> Dict[str, float]:
        """Get disk usage statistics"""
        disk = psutil.disk_usage('/')
        return {
            'total': disk.total / (1024**3),  # GB
            'used': disk.used / (1024**3),  # GB
            'free': disk.free / (1024**3),  # GB
            'percentage': (disk.used / disk.total) * 100
        }
    
    def get_running_processes(self) -> List[Dict]:
        """Get list of running processes with their stats"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
            try:
                proc_info = proc.info
                # Get memory usage in MB
                memory_mb = proc_info['memory_info'].rss / (1024 * 1024) if proc_info['memory_info'] else 0
                
                processes.append({
                    'pid': proc_info['pid'],
                    'name': proc_info['name'],
                    'cpu_percent': proc_info['cpu_percent'] or 0,
                    'memory_percent': proc_info['memory_percent'] or 0,
                    'memory_mb': round(memory_mb, 2)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Process might have terminated or we don't have access
                continue
        
        # Sort by CPU usage (descending)
        processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        return processes
    
    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics"""
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_usage': self.get_cpu_usage(),
            'memory': self.get_memory_usage(),
            'disk': self.get_disk_usage(),
            'processes': self.get_running_processes()[:20]  # Top 20 processes
        }
    
    def kill_process(self, pid: int) -> bool:
        """Kill a process by PID"""
        try:
            process = psutil.Process(pid)
            process.terminate()
            # Wait for process to terminate
            process.wait(timeout=3)
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
            return False
    
    def get_high_resource_processes(self, cpu_threshold: float = 10.0, memory_threshold: float = 5.0) -> List[Dict]:
        """Get processes consuming high CPU or memory"""
        high_resource_procs = []
        for proc in self.get_running_processes():
            if proc['cpu_percent'] > cpu_threshold or proc['memory_percent'] > memory_threshold:
                high_resource_procs.append(proc)
        return high_resource_procs

# Test the system monitor
if __name__ == "__main__":
    monitor = SystemMonitor()
    
    print("=== System Monitor Test ===")
    stats = monitor.get_system_stats()
    
    print(f"CPU Usage: {stats['cpu_usage']:.1f}%")
    print(f"Memory Usage: {stats['memory']['percentage']:.1f}% ({stats['memory']['used']:.1f}GB / {stats['memory']['total']:.1f}GB)")
    print(f"Disk Usage: {stats['disk']['percentage']:.1f}% ({stats['disk']['used']:.1f}GB / {stats['disk']['total']:.1f}GB)")
    
    print("\nTop 5 Processes by CPU:")
    for i, proc in enumerate(stats['processes'][:5]):
        print(f"{i+1}. {proc['name']} (PID: {proc['pid']}) - CPU: {proc['cpu_percent']:.1f}%, RAM: {proc['memory_mb']:.1f}MB")
