import psutil
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class ProcessRecommendation:
    """Data class for process optimization recommendations"""
    process_name: str
    pid: int
    cpu_percent: float
    memory_mb: float
    category: str
    recommendation: str
    alternative: Optional[str] = None
    priority: int = 1  # 1=low, 2=medium, 3=high priority for optimization

class ProcessManager:
    """Advanced process management with  -like recommendations"""
    
    def __init__(self):
        # Hardcoded mapping of resource-heavy apps to lightweight alternatives
        self.lightweight_alternatives = {
            'chrome.exe': 'Firefox or Edge (uses less RAM)',
            'firefox.exe': 'Edge or Chrome (better performance)',
            'code.exe': 'Notepad++ or Sublime Text (lighter IDE)',
            'atom.exe': 'VS Code or Notepad++ (faster startup)',
            'photoshop.exe': 'GIMP or Paint.NET (free alternative)',
            'illustrator.exe': 'Inkscape (free vector graphics)',
            'slack.exe': 'Discord or Teams web version',
            'discord.exe': 'Slack or web-based chat',
            'spotify.exe': 'Spotify Web Player (uses less RAM)',
            'steam.exe': 'Epic Games Launcher (lighter gaming client)',
            'skype.exe': 'Zoom or Teams (better performance)',
            'vlc.exe': 'Windows Media Player (lighter video)',
            'thunderbird.exe': 'Outlook or web email',
            'libreoffice.exe': 'Microsoft Office Online',
            'gimp.exe': 'Paint.NET (simpler image editing)',
            'blender.exe': 'SketchUp (lighter 3D modeling)',
            'obs64.exe': 'OBS Studio (already optimized)',
            'zoom.exe': 'Teams or Google Meet',
            'teams.exe': 'Zoom or Slack (depending on usage)'
        }
        
        # Process categories for better organization
        self.process_categories = {
            'browsers': ['chrome', 'firefox', 'edge', 'safari', 'opera', 'brave'],
            'development': ['code', 'atom', 'sublime', 'pycharm', 'intellij', 'eclipse'],
            'media': ['vlc', 'spotify', 'itunes', 'winamp', 'foobar', 'audacity'],
            'communication': ['slack', 'discord', 'skype', 'zoom', 'teams', 'telegram'],
            'gaming': ['steam', 'epic', 'origin', 'uplay', 'battlenet', 'gog'],
            'productivity': ['word', 'excel', 'powerpoint', 'libreoffice', 'notepad'],
            'graphics': ['photoshop', 'illustrator', 'gimp', 'inkscape', 'blender'],
            'system': ['explorer', 'dwm', 'winlogon', 'csrss', 'lsass', 'services']
        }
    
    def categorize_process(self, process_name: str) -> str:
        """Categorize a process based on its name"""
        process_lower = process_name.lower()
        
        for category, keywords in self.process_categories.items():
            for keyword in keywords:
                if keyword in process_lower:
                    return category
        
        return 'other'
    
    def get_process_recommendations(self, processes: List[Dict]) -> List[ProcessRecommendation]:
        """Generate intelligent recommendations for process optimization"""
        recommendations = []
        
        for proc in processes:
            process_name = proc['name'].lower()
            category = self.categorize_process(process_name)
            
            # Determine optimization priority and recommendation
            priority = 1
            recommendation = "Process is running normally"
            alternative = None
            
            # High CPU usage processes
            if proc['cpu_percent'] > 15:
                priority = 3
                recommendation = f"High CPU usage ({proc['cpu_percent']:.1f}%) - Consider closing if not needed"
            elif proc['cpu_percent'] > 8:
                priority = 2
                recommendation = f"Moderate CPU usage ({proc['cpu_percent']:.1f}%) - Monitor closely"
            
            # High memory usage processes
            if proc['memory_mb'] > 500:
                priority = max(priority, 3)
                recommendation = f"High memory usage ({proc['memory_mb']:.1f}MB) - Consider restarting or closing"
            elif proc['memory_mb'] > 200:
                priority = max(priority, 2)
                recommendation = f"Moderate memory usage ({proc['memory_mb']:.1f}MB) - Monitor for memory leaks"
            
            # Check for lightweight alternatives
            for heavy_app, light_alt in self.lightweight_alternatives.items():
                if heavy_app.lower().replace('.exe', '') in process_name:
                    alternative = light_alt
                    if priority < 2:
                        priority = 2
                    recommendation += f" | Alternative available: {light_alt}"
                    break
            
            # Special handling for system processes
            if category == 'system':
                priority = 1
                recommendation = "System process - Do not terminate"
                alternative = None
            
            # Browser-specific recommendations
            elif category == 'browsers' and proc['memory_mb'] > 300:
                priority = max(priority, 2)
                recommendation += " | Try closing unused tabs or extensions"
            
            # Development tools recommendations
            elif category == 'development' and proc['memory_mb'] > 400:
                priority = max(priority, 2)
                recommendation += " | Close unused projects or plugins"
            
            recommendations.append(ProcessRecommendation(
                process_name=proc['name'],
                pid=proc['pid'],
                cpu_percent=proc['cpu_percent'],
                memory_mb=proc['memory_mb'],
                category=category,
                recommendation=recommendation,
                alternative=alternative,
                priority=priority
            ))
        
        # Sort by priority (high to low) then by resource usage
        recommendations.sort(key=lambda x: (-x.priority, -x.cpu_percent, -x.memory_mb))
        return recommendations
    
    def get_optimization_candidates(self, processes: List[Dict], 
                                  cpu_threshold: float = 10.0, 
                                  memory_threshold_mb: float = 200.0) -> List[ProcessRecommendation]:
        """Get processes that are good candidates for optimization"""
        recommendations = self.get_process_recommendations(processes)
        
        candidates = []
        for rec in recommendations:
            # Skip system processes
            if rec.category == 'system':
                continue
            
            # Include high-priority processes or those exceeding thresholds
            if (rec.priority >= 2 or 
                rec.cpu_percent > cpu_threshold or 
                rec.memory_mb > memory_threshold_mb):
                candidates.append(rec)
        
        return candidates[:10]  # Return top 10 candidates
    
    def generate_optimization_report(self, processes: List[Dict]) -> Dict:
        """Generate a comprehensive optimization report"""
        recommendations = self.get_process_recommendations(processes)
        candidates = self.get_optimization_candidates(processes)
        
        # Calculate statistics
        total_processes = len(processes)
        high_priority_count = len([r for r in recommendations if r.priority == 3])
        medium_priority_count = len([r for r in recommendations if r.priority == 2])
        
        # Calculate total resource usage
        total_cpu = sum(p['cpu_percent'] for p in processes)
        total_memory_mb = sum(p['memory_mb'] for p in processes)
        
        # Category breakdown
        category_stats = {}
        for rec in recommendations:
            if rec.category not in category_stats:
                category_stats[rec.category] = {'count': 0, 'cpu': 0, 'memory': 0}
            category_stats[rec.category]['count'] += 1
            category_stats[rec.category]['cpu'] += rec.cpu_percent
            category_stats[rec.category]['memory'] += rec.memory_mb
        
        return {
            'total_processes': total_processes,
            'high_priority_issues': high_priority_count,
            'medium_priority_issues': medium_priority_count,
            'optimization_candidates': len(candidates),
            'total_cpu_usage': total_cpu,
            'total_memory_usage_mb': total_memory_mb,
            'category_breakdown': category_stats,
            'top_recommendations': candidates[:5],
            'alternatives_available': len([r for r in recommendations if r.alternative])
        }
    
    def kill_process_safe(self, pid: int, process_name: str) -> Tuple[bool, str]:
        """Safely kill a process with additional checks"""
        try:
            process = psutil.Process(pid)
            
            # Safety check - don't kill critical system processes
            critical_processes = ['explorer.exe', 'dwm.exe', 'winlogon.exe', 'csrss.exe', 
                                'lsass.exe', 'services.exe', 'smss.exe', 'wininit.exe']
            
            if process_name.lower() in [p.lower() for p in critical_processes]:
                return False, f"Cannot terminate critical system process: {process_name}"
            
            # Try graceful termination first
            process.terminate()
            
            # Wait for process to terminate gracefully
            try:
                process.wait(timeout=3)
                return True, f"Process {process_name} terminated successfully"
            except psutil.TimeoutExpired:
                # Force kill if graceful termination fails
                process.kill()
                process.wait(timeout=2)
                return True, f"Process {process_name} force-killed successfully"
                
        except psutil.NoSuchProcess:
            return False, f"Process {process_name} no longer exists"
        except psutil.AccessDenied:
            return False, f"Access denied - cannot terminate {process_name} (try running as administrator)"
        except Exception as e:
            return False, f"Error terminating {process_name}: {str(e)}"
    
    def bulk_optimize(self, processes: List[Dict], 
                     cpu_threshold: float = 15.0, 
                     memory_threshold_mb: float = 300.0) -> Dict:
        """Perform bulk optimization by terminating resource-heavy processes"""
        candidates = self.get_optimization_candidates(processes, cpu_threshold, memory_threshold_mb)
        
        results = {
            'attempted': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'details': []
        }
        
        for candidate in candidates:
            # Skip if it's a critical process or has low priority
            if candidate.category == 'system' or candidate.priority < 2:
                results['skipped'] += 1
                results['details'].append(f"Skipped {candidate.process_name} (system/low priority)")
                continue
            
            results['attempted'] += 1
            success, message = self.kill_process_safe(candidate.pid, candidate.process_name)
            
            if success:
                results['successful'] += 1
            else:
                results['failed'] += 1
            
            results['details'].append(message)
        
        return results

# Test the process manager
if __name__ == "__main__":
    import sys
    sys.path.append('.')
    from system_monitor import SystemMonitor
    
    monitor = SystemMonitor()
    manager = ProcessManager()
    
    print("=== Process Management Test ===")
    processes = monitor.get_running_processes()[:20]
    
    print("\n1. Process Recommendations:")
    recommendations = manager.get_process_recommendations(processes)
    for i, rec in enumerate(recommendations[:10]):
        print(f"{i+1:2d}. {rec.process_name:<20} | Priority: {rec.priority} | {rec.recommendation}")
        if rec.alternative:
            print(f"    Alternative: {rec.alternative}")
    
    print("\n2. Optimization Report:")
    report = manager.generate_optimization_report(processes)
    print(f"Total Processes: {report['total_processes']}")
    print(f"High Priority Issues: {report['high_priority_issues']}")
    print(f"Medium Priority Issues: {report['medium_priority_issues']}")
    print(f"Optimization Candidates: {report['optimization_candidates']}")
    print(f"Alternatives Available: {report['alternatives_available']}")
