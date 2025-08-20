#!/usr/bin/env python3
"""
Test script to verify system monitoring functionality
"""

from system_monitor import SystemMonitor
import time

def main():
    print("Testing System Monitor...")
    monitor = SystemMonitor()
    
    # Test basic functionality
    print("\n1. Testing CPU monitoring...")
    cpu_usage = monitor.get_cpu_usage()
    print(f"Current CPU usage: {cpu_usage:.1f}%")
    
    print("\n2. Testing memory monitoring...")
    memory = monitor.get_memory_usage()
    print(f"Memory: {memory['used']:.1f}GB / {memory['total']:.1f}GB ({memory['percentage']:.1f}%)")
    
    print("\n3. Testing disk monitoring...")
    disk = monitor.get_disk_usage()
    print(f"Disk: {disk['used']:.1f}GB / {disk['total']:.1f}GB ({disk['percentage']:.1f}%)")
    
    print("\n4. Testing process monitoring...")
    processes = monitor.get_running_processes()
    print(f"Found {len(processes)} running processes")
    
    print("\nTop 10 processes by CPU usage:")
    for i, proc in enumerate(processes[:10]):
        print(f"{i+1:2d}. {proc['name']:<20} PID:{proc['pid']:<8} CPU:{proc['cpu_percent']:<6.1f}% RAM:{proc['memory_mb']:<8.1f}MB")
    
    print("\n5. Testing high resource process detection...")
    high_resource = monitor.get_high_resource_processes(cpu_threshold=5.0, memory_threshold=3.0)
    print(f"Found {len(high_resource)} high resource processes")
    
    for proc in high_resource[:5]:
        print(f"- {proc['name']} (PID: {proc['pid']}) - CPU: {proc['cpu_percent']:.1f}%, RAM: {proc['memory_mb']:.1f}MB")
    
    print("\n6. Testing continuous monitoring (5 seconds)...")
    for i in range(5):
        stats = monitor.get_system_stats()
        print(f"[{i+1}/5] CPU: {stats['cpu_usage']:.1f}% | RAM: {stats['memory']['percentage']:.1f}% | Processes: {len(stats['processes'])}")
        time.sleep(1)
    
    print("\nSystem monitoring test completed successfully!")

if __name__ == "__main__":
    main()
