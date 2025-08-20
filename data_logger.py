import sqlite3
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import os

@dataclass
class SystemSnapshot:
    """Data class for system performance snapshots"""
    timestamp: str
    cpu_usage: float
    memory_total_gb: float
    memory_used_gb: float
    memory_percentage: float
    disk_total_gb: float
    disk_used_gb: float
    disk_percentage: float
    process_count: int
    high_cpu_processes: int
    high_memory_processes: int

@dataclass
class ProcessSnapshot:
    """Data class for individual process snapshots"""
    timestamp: str
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    memory_mb: float
    category: str

@dataclass
class OptimizationEvent:
    """Data class for optimization events"""
    timestamp: str
    event_type: str  # 'manual_kill', 'bulk_optimize', 'smart_optimize'
    process_name: str
    pid: int
    cpu_before: float
    memory_before: float
    success: bool
    details: str

class DataLogger:
    """SQLite-based data logging system for system performance tracking"""
    
    def __init__(self, db_path: str = "scripts/system_optimizer.db"):
        self.db_path = db_path
        self.ensure_db_directory()
        self.init_database()
    
    def ensure_db_directory(self):
        """Ensure the database directory exists"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def init_database(self):
        """Initialize the database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # System performance snapshots table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    cpu_usage REAL NOT NULL,
                    memory_total_gb REAL NOT NULL,
                    memory_used_gb REAL NOT NULL,
                    memory_percentage REAL NOT NULL,
                    disk_total_gb REAL NOT NULL,
                    disk_used_gb REAL NOT NULL,
                    disk_percentage REAL NOT NULL,
                    process_count INTEGER NOT NULL,
                    high_cpu_processes INTEGER NOT NULL,
                    high_memory_processes INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Process snapshots table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS process_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    pid INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    cpu_percent REAL NOT NULL,
                    memory_percent REAL NOT NULL,
                    memory_mb REAL NOT NULL,
                    category TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Optimization events table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS optimization_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    process_name TEXT NOT NULL,
                    pid INTEGER NOT NULL,
                    cpu_before REAL NOT NULL,
                    memory_before REAL NOT NULL,
                    success BOOLEAN NOT NULL,
                    details TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # System alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    alert_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    resolved BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Performance trends table (aggregated data)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS performance_trends (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    hour INTEGER NOT NULL,
                    avg_cpu REAL NOT NULL,
                    avg_memory REAL NOT NULL,
                    avg_disk REAL NOT NULL,
                    avg_processes INTEGER NOT NULL,
                    peak_cpu REAL NOT NULL,
                    peak_memory REAL NOT NULL,
                    optimization_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(date, hour)
                )
            ''')
            
            # Create indexes for better query performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_system_timestamp ON system_snapshots(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_process_timestamp ON process_snapshots(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_timestamp ON optimization_events(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trends_date_hour ON performance_trends(date, hour)')
            
            conn.commit()
    
    def log_system_snapshot(self, system_data: Dict, processes: List[Dict], process_manager=None):
        """Log a complete system performance snapshot"""
        timestamp = datetime.now().isoformat()
        
        # Count high resource processes
        high_cpu_count = len([p for p in processes if p['cpu_percent'] > 10])
        high_memory_count = len([p for p in processes if p['memory_mb'] > 200])
        
        # Create system snapshot
        snapshot = SystemSnapshot(
            timestamp=timestamp,
            cpu_usage=system_data['cpu_usage'],
            memory_total_gb=system_data['memory']['total'],
            memory_used_gb=system_data['memory']['used'],
            memory_percentage=system_data['memory']['percentage'],
            disk_total_gb=system_data['disk']['total'],
            disk_used_gb=system_data['disk']['used'],
            disk_percentage=system_data['disk']['percentage'],
            process_count=len(processes),
            high_cpu_processes=high_cpu_count,
            high_memory_processes=high_memory_count
        )
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Insert system snapshot
            cursor.execute('''
                INSERT INTO system_snapshots 
                (timestamp, cpu_usage, memory_total_gb, memory_used_gb, memory_percentage,
                 disk_total_gb, disk_used_gb, disk_percentage, process_count, 
                 high_cpu_processes, high_memory_processes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                snapshot.timestamp, snapshot.cpu_usage, snapshot.memory_total_gb,
                snapshot.memory_used_gb, snapshot.memory_percentage, snapshot.disk_total_gb,
                snapshot.disk_used_gb, snapshot.disk_percentage, snapshot.process_count,
                snapshot.high_cpu_processes, snapshot.high_memory_processes
            ))
            
            # Log top processes (limit to top 20 to avoid database bloat)
            top_processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:20]
            
            for proc in top_processes:
                category = 'other'
                if process_manager:
                    category = process_manager.categorize_process(proc['name'])
                
                cursor.execute('''
                    INSERT INTO process_snapshots 
                    (timestamp, pid, name, cpu_percent, memory_percent, memory_mb, category)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    timestamp, proc['pid'], proc['name'], proc['cpu_percent'],
                    proc['memory_percent'], proc['memory_mb'], category
                ))
            
            conn.commit()
        
        # Update performance trends
        self.update_performance_trends(snapshot)
        
        # Check for alerts
        self.check_and_log_alerts(snapshot)
    
    def log_optimization_event(self, event_type: str, process_name: str, pid: int, 
                             cpu_before: float, memory_before: float, success: bool, details: str = ""):
        """Log an optimization event"""
        event = OptimizationEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            process_name=process_name,
            pid=pid,
            cpu_before=cpu_before,
            memory_before=memory_before,
            success=success,
            details=details
        )
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO optimization_events 
                (timestamp, event_type, process_name, pid, cpu_before, memory_before, success, details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                event.timestamp, event.event_type, event.process_name, event.pid,
                event.cpu_before, event.memory_before, event.success, event.details
            ))
            conn.commit()
    
    def update_performance_trends(self, snapshot: SystemSnapshot):
        """Update hourly performance trends"""
        dt = datetime.fromisoformat(snapshot.timestamp)
        date_str = dt.date().isoformat()
        hour = dt.hour
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Check if trend record exists for this hour
            cursor.execute('''
                SELECT avg_cpu, avg_memory, avg_disk, avg_processes, peak_cpu, peak_memory, optimization_count
                FROM performance_trends WHERE date = ? AND hour = ?
            ''', (date_str, hour))
            
            result = cursor.fetchone()
            
            if result:
                # Update existing record
                avg_cpu, avg_memory, avg_disk, avg_processes, peak_cpu, peak_memory, opt_count = result
                
                # Simple moving average update (could be improved with proper sample counting)
                new_avg_cpu = (avg_cpu + snapshot.cpu_usage) / 2
                new_avg_memory = (avg_memory + snapshot.memory_percentage) / 2
                new_avg_disk = (avg_disk + snapshot.disk_percentage) / 2
                new_avg_processes = (avg_processes + snapshot.process_count) / 2
                new_peak_cpu = max(peak_cpu, snapshot.cpu_usage)
                new_peak_memory = max(peak_memory, snapshot.memory_percentage)
                
                cursor.execute('''
                    UPDATE performance_trends 
                    SET avg_cpu = ?, avg_memory = ?, avg_disk = ?, avg_processes = ?,
                        peak_cpu = ?, peak_memory = ?
                    WHERE date = ? AND hour = ?
                ''', (new_avg_cpu, new_avg_memory, new_avg_disk, new_avg_processes,
                      new_peak_cpu, new_peak_memory, date_str, hour))
            else:
                # Insert new record
                cursor.execute('''
                    INSERT INTO performance_trends 
                    (date, hour, avg_cpu, avg_memory, avg_disk, avg_processes, peak_cpu, peak_memory)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (date_str, hour, snapshot.cpu_usage, snapshot.memory_percentage,
                      snapshot.disk_percentage, snapshot.process_count, 
                      snapshot.cpu_usage, snapshot.memory_percentage))
            
            conn.commit()
    
    def check_and_log_alerts(self, snapshot: SystemSnapshot):
        """Check system conditions and log alerts"""
        alerts = []
        
        # CPU alerts
        if snapshot.cpu_usage > 90:
            alerts.append(("cpu_critical", "critical", f"CPU usage critically high: {snapshot.cpu_usage:.1f}%"))
        elif snapshot.cpu_usage > 75:
            alerts.append(("cpu_high", "warning", f"CPU usage high: {snapshot.cpu_usage:.1f}%"))
        
        # Memory alerts
        if snapshot.memory_percentage > 90:
            alerts.append(("memory_critical", "critical", f"Memory usage critically high: {snapshot.memory_percentage:.1f}%"))
        elif snapshot.memory_percentage > 80:
            alerts.append(("memory_high", "warning", f"Memory usage high: {snapshot.memory_percentage:.1f}%"))
        
        # Disk alerts
        if snapshot.disk_percentage > 95:
            alerts.append(("disk_critical", "critical", f"Disk usage critically high: {snapshot.disk_percentage:.1f}%"))
        elif snapshot.disk_percentage > 85:
            alerts.append(("disk_high", "warning", f"Disk usage high: {snapshot.disk_percentage:.1f}%"))
        
        # Process count alerts
        if snapshot.process_count > 300:
            alerts.append(("process_count_high", "warning", f"High process count: {snapshot.process_count}"))
        
        # High resource process alerts
        if snapshot.high_cpu_processes > 5:
            alerts.append(("high_cpu_processes", "warning", f"Many high-CPU processes: {snapshot.high_cpu_processes}"))
        
        if snapshot.high_memory_processes > 10:
            alerts.append(("high_memory_processes", "warning", f"Many high-memory processes: {snapshot.high_memory_processes}"))
        
        # Log alerts
        if alerts:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                for alert_type, severity, message in alerts:
                    cursor.execute('''
                        INSERT INTO system_alerts (timestamp, alert_type, severity, message)
                        VALUES (?, ?, ?, ?)
                    ''', (snapshot.timestamp, alert_type, severity, message))
                conn.commit()
    
    def get_recent_snapshots(self, hours: int = 24) -> List[Dict]:
        """Get recent system snapshots for analysis"""
        cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM system_snapshots 
                WHERE timestamp > ? 
                ORDER BY timestamp DESC
            ''', (cutoff_time,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_performance_trends(self, days: int = 7) -> List[Dict]:
        """Get performance trends for the specified number of days"""
        cutoff_date = (datetime.now() - timedelta(days=days)).date().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM performance_trends 
                WHERE date > ? 
                ORDER BY date DESC, hour DESC
            ''', (cutoff_date,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_optimization_history(self, days: int = 7) -> List[Dict]:
        """Get optimization event history"""
        cutoff_time = (datetime.now() - timedelta(days=days)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM optimization_events 
                WHERE timestamp > ? 
                ORDER BY timestamp DESC
            ''', (cutoff_time,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_active_alerts(self) -> List[Dict]:
        """Get unresolved system alerts"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM system_alerts 
                WHERE resolved = FALSE 
                ORDER BY timestamp DESC
            ''', )
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def resolve_alert(self, alert_id: int):
        """Mark an alert as resolved"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE system_alerts SET resolved = TRUE WHERE id = ?', (alert_id,))
            conn.commit()
    
    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Count records in each table
            tables = ['system_snapshots', 'process_snapshots', 'optimization_events', 'system_alerts', 'performance_trends']
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                stats[f'{table}_count'] = cursor.fetchone()[0]
            
            # Get date range
            cursor.execute('SELECT MIN(timestamp), MAX(timestamp) FROM system_snapshots')
            min_date, max_date = cursor.fetchone()
            stats['data_range'] = {'start': min_date, 'end': max_date}
            
            # Get database file size
            if os.path.exists(self.db_path):
                stats['db_size_mb'] = os.path.getsize(self.db_path) / (1024 * 1024)
            else:
                stats['db_size_mb'] = 0
            
            return stats
    
    def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old data to prevent database bloat"""
        cutoff_time = (datetime.now() - timedelta(days=days_to_keep)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Clean up old snapshots (keep detailed data for specified days)
            cursor.execute('DELETE FROM system_snapshots WHERE timestamp < ?', (cutoff_time,))
            cursor.execute('DELETE FROM process_snapshots WHERE timestamp < ?', (cutoff_time,))
            
            # Clean up resolved alerts older than specified days
            cursor.execute('DELETE FROM system_alerts WHERE timestamp < ? AND resolved = TRUE', (cutoff_time,))
            
            # Keep optimization events for longer (they're smaller and more valuable)
            old_events_cutoff = (datetime.now() - timedelta(days=days_to_keep * 2)).isoformat()
            cursor.execute('DELETE FROM optimization_events WHERE timestamp < ?', (old_events_cutoff,))
            
            conn.commit()
            
            # Vacuum database to reclaim space
            cursor.execute('VACUUM')
    
    def export_data(self, output_file: str, days: int = 7) -> bool:
        """Export data to JSON file"""
        try:
            data = {
                'export_timestamp': datetime.now().isoformat(),
                'days_exported': days,
                'system_snapshots': self.get_recent_snapshots(days * 24),
                'performance_trends': self.get_performance_trends(days),
                'optimization_history': self.get_optimization_history(days),
                'active_alerts': self.get_active_alerts(),
                'database_stats': self.get_database_stats()
            }
            
            with open(output_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Export error: {e}")
            return False

# Test the data logger
if __name__ == "__main__":
    import sys
    sys.path.append('.')
    from system_monitor import SystemMonitor
    from process_manager import ProcessManager
    
    print("=== Data Logger Test ===")
    
    # Initialize components
    logger = DataLogger()
    monitor = SystemMonitor()
    process_manager = ProcessManager()
    
    print("1. Testing database initialization...")
    stats = logger.get_database_stats()
    print(f"Database initialized. Size: {stats['db_size_mb']:.2f}MB")
    
    print("\n2. Testing system snapshot logging...")
    system_data = monitor.get_system_stats()
    processes = system_data['processes']
    
    logger.log_system_snapshot(system_data, processes, process_manager)
    print("System snapshot logged successfully")
    
    print("\n3. Testing optimization event logging...")
    logger.log_optimization_event(
        event_type="test_event",
        process_name="test_process",
        pid=12345,
        cpu_before=15.5,
        memory_before=200.0,
        success=True,
        details="Test optimization event"
    )
    print("Optimization event logged successfully")
    
    print("\n4. Testing data retrieval...")
    recent_snapshots = logger.get_recent_snapshots(1)  # Last hour
    print(f"Retrieved {len(recent_snapshots)} recent snapshots")
    
    trends = logger.get_performance_trends(1)  # Last day
    print(f"Retrieved {len(trends)} performance trend records")
    
    alerts = logger.get_active_alerts()
    print(f"Found {len(alerts)} active alerts")
    
    print("\n5. Testing data export...")
    export_success = logger.export_data("scripts/test_export.json", days=1)
    print(f"Data export {'successful' if export_success else 'failed'}")
    
    print("\nData logging system test completed!")
