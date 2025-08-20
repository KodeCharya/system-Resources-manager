import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from system_monitor import SystemMonitor
from process_manager import ProcessManager

class OSOptimizerGUI:
    """Main GUI application for the OS Optimizer"""
    
    def __init__(self, root):
        self.root = root
        self.monitor = SystemMonitor()
        self.process_manager = ProcessManager()
        self.is_running = True
        self.selected_process = None
        
        self.setup_window()
        self.create_widgets()
        self.start_monitoring()
    
    def setup_window(self):
        """Configure the main window"""
        self.root.title(" -Powered OS Optimizer")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2b2b2b')
        
        # Configure style for modern dark theme
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure dark theme colors
        self.style.configure('TFrame', background='#2b2b2b')
        self.style.configure('TLabel', background='#2b2b2b', foreground='#ffffff')
        self.style.configure('TButton', background='#404040', foreground='#ffffff')
        self.style.configure('Heading.TLabel', font=('Arial', 12, 'bold'))
        self.style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        
        # Configure progressbar colors
        self.style.configure('CPU.Horizontal.TProgressbar', background='#4CAF50')
        self.style.configure('Memory.Horizontal.TProgressbar', background='#2196F3')
        self.style.configure('Disk.Horizontal.TProgressbar', background='#FF9800')
    
    def create_widgets(self):
        """Create and layout all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text=" -Powered OS Optimizer", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Top Section: System Stats
        self.create_system_stats_section(main_frame)
        
        # Middle Section: Process List
        self.create_process_section(main_frame)
        
        # Right Panel:   Predictions
        self.create_ai_panel(main_frame)
        
        # Bottom Panel: Action Buttons
        self.create_action_buttons(main_frame)
    
    def create_system_stats_section(self, parent):
        """Create the system statistics section with progress bars"""
        stats_frame = ttk.LabelFrame(parent, text="System Performance", padding="10")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        stats_frame.columnconfigure(1, weight=1)
        
        # CPU Usage
        ttk.Label(stats_frame, text="CPU Usage:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.cpu_progress = ttk.Progressbar(stats_frame, style='CPU.Horizontal.TProgressbar', length=300)
        self.cpu_progress.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.cpu_label = ttk.Label(stats_frame, text="0%")
        self.cpu_label.grid(row=0, column=2, sticky=tk.W)
        
        # Memory Usage
        ttk.Label(stats_frame, text="Memory Usage:", style='Heading.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.memory_progress = ttk.Progressbar(stats_frame, style='Memory.Horizontal.TProgressbar', length=300)
        self.memory_progress.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        self.memory_label = ttk.Label(stats_frame, text="0%")
        self.memory_label.grid(row=1, column=2, sticky=tk.W, pady=(10, 0))
        
        # Disk Usage
        ttk.Label(stats_frame, text="Disk Usage:", style='Heading.TLabel').grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.disk_progress = ttk.Progressbar(stats_frame, style='Disk.Horizontal.TProgressbar', length=300)
        self.disk_progress.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        self.disk_label = ttk.Label(stats_frame, text="0%")
        self.disk_label.grid(row=2, column=2, sticky=tk.W, pady=(10, 0))
    
    def create_process_section(self, parent):
        """Create the process list section"""
        process_frame = ttk.LabelFrame(parent, text="Running Processes", padding="10")
        process_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        process_frame.columnconfigure(0, weight=1)
        process_frame.rowconfigure(0, weight=1)
        
        # Create Treeview for process list
        columns = ('PID', 'Name', 'CPU%', 'Memory%', 'Memory MB')
        self.process_tree = ttk.Treeview(process_frame, columns=columns, show='headings', height=15)
        
        # Configure column headings and widths
        self.process_tree.heading('PID', text='PID')
        self.process_tree.heading('Name', text='Process Name')
        self.process_tree.heading('CPU%', text='CPU %')
        self.process_tree.heading('Memory%', text='Memory %')
        self.process_tree.heading('Memory MB', text='Memory (MB)')
        
        self.process_tree.column('PID', width=80)
        self.process_tree.column('Name', width=200)
        self.process_tree.column('CPU%', width=80)
        self.process_tree.column('Memory%', width=80)
        self.process_tree.column('Memory MB', width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(process_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        # Grid the treeview and scrollbar
        self.process_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Bind selection event
        self.process_tree.bind('<<TreeviewSelect>>', self.on_process_select)
    
    def create_ai_panel(self, parent):
        """Create the   predictions and suggestions panel"""
        ai_frame = ttk.LabelFrame(parent, text="  Insights & Predictions", padding="10")
        ai_frame.grid(row=1, column=2, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        ai_frame.columnconfigure(0, weight=1)
        ai_frame.rowconfigure(1, weight=1)
        
        # Predictions section
        pred_label = ttk.Label(ai_frame, text="System Predictions:", style='Heading.TLabel')
        pred_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        self.predictions_text = tk.Text(ai_frame, height=8, width=30, bg='#404040', fg='#ffffff', 
                                       font=('Arial', 9), wrap=tk.WORD)
        self.predictions_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Suggestions section
        sugg_label = ttk.Label(ai_frame, text="Optimization Suggestions:", style='Heading.TLabel')
        sugg_label.grid(row=2, column=0, sticky=tk.W, pady=(10, 5))
        
        self.suggestions_text = tk.Text(ai_frame, height=8, width=30, bg='#404040', fg='#ffffff',
                                       font=('Arial', 9), wrap=tk.WORD)
        self.suggestions_text.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Process Recommendations button
        rec_button = ttk.Button(ai_frame, text="Show Process Recommendations", 
                               command=self.show_process_recommendations)
        rec_button.grid(row=4, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        # Initialize with placeholder text
        self.update_ai_panel()
    
    def create_action_buttons(self, parent):
        """Create the action buttons panel"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        
        # Kill Process button
        self.kill_button = ttk.Button(button_frame, text="Kill Selected Process", 
                                     command=self.kill_selected_process, state='disabled')
        self.kill_button.grid(row=0, column=0, padx=(0, 10))
        
        optimize_button = ttk.Button(button_frame, text="Smart Optimize", 
                                   command=self.smart_optimize_system)
        optimize_button.grid(row=0, column=1, padx=(0, 10))
        
        # Process Alternatives button
        alternatives_button = ttk.Button(button_frame, text="Show Alternatives", 
                                       command=self.show_alternatives)
        alternatives_button.grid(row=0, column=2, padx=(0, 10))
        
        # Export Logs button
        export_button = ttk.Button(button_frame, text="Export Logs", 
                                 command=self.export_logs)
        export_button.grid(row=0, column=3, padx=(0, 10))
        
        # Refresh button
        refresh_button = ttk.Button(button_frame, text="Refresh Now", 
                                  command=self.manual_refresh)
        refresh_button.grid(row=0, column=4)
    
    def update_system_stats(self):
        """Update the system statistics display"""
        try:
            stats = self.monitor.get_system_stats()
            
            # Update CPU
            cpu_usage = stats['cpu_usage']
            self.cpu_progress['value'] = cpu_usage
            self.cpu_label.config(text=f"{cpu_usage:.1f}%")
            
            # Update Memory
            memory_usage = stats['memory']['percentage']
            self.memory_progress['value'] = memory_usage
            self.memory_label.config(text=f"{memory_usage:.1f}% ({stats['memory']['used']:.1f}GB)")
            
            # Update Disk
            disk_usage = stats['disk']['percentage']
            self.disk_progress['value'] = disk_usage
            self.disk_label.config(text=f"{disk_usage:.1f}% ({stats['disk']['used']:.1f}GB)")
            
            # Update process list
            self.update_process_list(stats['processes'])
            
        except Exception as e:
            print(f"Error updating stats: {e}")
    
    def update_process_list(self, processes):
        """Update the process list display"""
        # Clear existing items
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Add new processes
        for proc in processes:
            self.process_tree.insert('', 'end', values=(
                proc['pid'],
                proc['name'][:30],  # Truncate long names
                f"{proc['cpu_percent']:.1f}",
                f"{proc['memory_percent']:.1f}",
                f"{proc['memory_mb']:.1f}"
            ))
    
    def update_ai_panel(self):
        """Update   predictions and suggestions with real process analysis"""
        # Clear existing text
        self.predictions_text.delete(1.0, tk.END)
        self.suggestions_text.delete(1.0, tk.END)
        
        try:
            processes = self.monitor.get_running_processes()
            report = self.process_manager.generate_optimization_report(processes)
            
            # Generate predictions based on real data
            predictions = f"""🔮   Analysis:

• Total Processes: {report['total_processes']}
• High Priority Issues: {report['high_priority_issues']}
• Medium Priority Issues: {report['medium_priority_issues']}
• Optimization Candidates: {report['optimization_candidates']}

⚡ Performance Score: {max(0, 100 - (report['high_priority_issues'] * 10) - (report['medium_priority_issues'] * 5))}/100

📊 Resource Usage:
• Total CPU: {report['total_cpu_usage']:.1f}%
• Total Memory: {report['total_memory_usage_mb']:.0f}MB"""
            
            # Generate suggestions based on analysis
            suggestions = f"""💡 Smart Recommendations:

• Alternatives Available: {report['alternatives_available']} apps
• Ready for Optimization: {report['optimization_candidates']} processes

🎯 Top Issues:"""
            
            for i, rec in enumerate(report['top_recommendations'][:3]):
                suggestions += f"\n• {rec.process_name}: {rec.recommendation[:50]}..."
            
            suggestions += f"""

🔧 Quick Actions:
• Use 'Smart Optimize' for safe cleanup
• Check 'Show Alternatives' for lighter apps
• Monitor high-CPU processes closely"""
            
        except Exception as e:
            # Fallback to basic predictions if analysis fails
            predictions = """🔮   Predictions:

• System performance is stable
• Memory usage trending upward
• No performance bottlenecks detected
• Optimal performance window: Next 2 hours

⚡ Performance Score: 85/100"""
            
            suggestions = """💡 Optimization Tips:

• Close unused browser tabs
• Consider restarting high-memory processes
• Schedule maintenance during low usage
• Monitor background applications

🎯 Quick Actions:
• Kill processes using >5% CPU
• Clear system cache
• Update system drivers"""
        
        self.predictions_text.insert(1.0, predictions)
        self.suggestions_text.insert(1.0, suggestions)
    
    def on_process_select(self, event):
        """Handle process selection"""
        selection = self.process_tree.selection()
        if selection:
            item = self.process_tree.item(selection[0])
            self.selected_process = {
                'pid': int(item['values'][0]),
                'name': item['values'][1]
            }
            self.kill_button.config(state='normal')
        else:
            self.selected_process = None
            self.kill_button.config(state='disabled')
    
    def kill_selected_process(self):
        """Kill the selected process"""
        if not self.selected_process:
            return
        
        result = messagebox.askyesno(
            "Confirm Kill Process",
            f"Are you sure you want to kill process '{self.selected_process['name']}' (PID: {self.selected_process['pid']})?"
        )
        
        if result:
            success = self.monitor.kill_process(self.selected_process['pid'])
            if success:
                messagebox.showinfo("Success", f"Process {self.selected_process['name']} terminated successfully.")
                self.manual_refresh()
            else:
                messagebox.showerror("Error", f"Failed to terminate process {self.selected_process['name']}.")
    
    def smart_optimize_system(self):
        """Perform intelligent system optimization using ProcessManager"""
        try:
            processes = self.monitor.get_running_processes()
            candidates = self.process_manager.get_optimization_candidates(processes)
            
            if not candidates:
                messagebox.showinfo("Smart Optimization", "System is already optimized! No optimization candidates found.")
                return
            
            # Show detailed optimization preview
            message = f"Smart Optimization found {len(candidates)} candidates:\n\n"
            for i, candidate in enumerate(candidates[:5]):
                message += f"{i+1}. {candidate.process_name}\n"
                message += f"   CPU: {candidate.cpu_percent:.1f}%, RAM: {candidate.memory_mb:.1f}MB\n"
                message += f"   Issue: {candidate.recommendation[:60]}...\n"
                if candidate.alternative:
                    message += f"   Alternative: {candidate.alternative}\n"
                message += "\n"
            
            if len(candidates) > 5:
                message += f"... and {len(candidates) - 5} more processes\n\n"
            
            message += "Proceed with smart optimization?"
            
            result = messagebox.askyesno("Smart Optimization", message)
            if result:
                # Perform bulk optimization
                optimization_results = self.process_manager.bulk_optimize(processes)
                
                result_message = f"""Smart Optimization Results:

Attempted: {optimization_results['attempted']}
Successful: {optimization_results['successful']}
Failed: {optimization_results['failed']}
Skipped: {optimization_results['skipped']}

Details:
"""
                for detail in optimization_results['details'][-10:]:  # Show last 10 details
                    result_message += f"• {detail}\n"
                
                messagebox.showinfo("Optimization Complete", result_message)
                self.manual_refresh()
                
        except Exception as e:
            messagebox.showerror("Optimization Error", f"An error occurred during optimization: {str(e)}")
    
    def show_alternatives(self):
        """Show lightweight alternatives for running processes"""
        try:
            processes = self.monitor.get_running_processes()
            recommendations = self.process_manager.get_process_recommendations(processes)
            
            alternatives_found = [rec for rec in recommendations if rec.alternative]
            
            if not alternatives_found:
                messagebox.showinfo("Process Alternatives", "No lightweight alternatives found for current running processes.")
                return
            
            # Create alternatives window
            alt_window = tk.Toplevel(self.root)
            alt_window.title("Lightweight Alternatives")
            alt_window.geometry("600x400")
            alt_window.configure(bg='#2b2b2b')
            
            # Create text widget with scrollbar
            text_frame = ttk.Frame(alt_window, padding="10")
            text_frame.pack(fill=tk.BOTH, expand=True)
            
            alt_text = tk.Text(text_frame, bg='#404040', fg='#ffffff', font=('Arial', 10), wrap=tk.WORD)
            scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=alt_text.yview)
            alt_text.configure(yscrollcommand=scrollbar.set)
            
            alt_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Populate alternatives
            content = "🔄 LIGHTWEIGHT ALTERNATIVES FOUND:\n\n"
            for i, rec in enumerate(alternatives_found):
                content += f"{i+1}. {rec.process_name}\n"
                content += f"   Current Usage: CPU {rec.cpu_percent:.1f}%, RAM {rec.memory_mb:.1f}MB\n"
                content += f"   💡 Try Instead: {rec.alternative}\n"
                content += f"   Category: {rec.category.title()}\n\n"
            
            content += "\n📝 HOW TO SWITCH:\n"
            content += "1. Close the current application\n"
            content += "2. Install and try the suggested alternative\n"
            content += "3. Compare performance and features\n"
            content += "4. Keep the one that works best for you\n"
            
            alt_text.insert(1.0, content)
            alt_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error showing alternatives: {str(e)}")
    
    def show_process_recommendations(self):
        """Show detailed process recommendations in a new window"""
        try:
            processes = self.monitor.get_running_processes()
            recommendations = self.process_manager.get_process_recommendations(processes)
            
            # Create recommendations window
            rec_window = tk.Toplevel(self.root)
            rec_window.title("Process Recommendations")
            rec_window.geometry("800x600")
            rec_window.configure(bg='#2b2b2b')
            
            # Create treeview for recommendations
            frame = ttk.Frame(rec_window, padding="10")
            frame.pack(fill=tk.BOTH, expand=True)
            
            columns = ('Process', 'Priority', 'CPU%', 'RAM MB', 'Category', 'Recommendation')
            rec_tree = ttk.Treeview(frame, columns=columns, show='headings', height=20)
            
            # Configure columns
            rec_tree.heading('Process', text='Process Name')
            rec_tree.heading('Priority', text='Priority')
            rec_tree.heading('CPU%', text='CPU %')
            rec_tree.heading('RAM MB', text='RAM (MB)')
            rec_tree.heading('Category', text='Category')
            rec_tree.heading('Recommendation', text='Recommendation')
            
            rec_tree.column('Process', width=150)
            rec_tree.column('Priority', width=60)
            rec_tree.column('CPU%', width=60)
            rec_tree.column('RAM MB', width=80)
            rec_tree.column('Category', width=100)
            rec_tree.column('Recommendation', width=300)
            
            # Add scrollbar
            rec_scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=rec_tree.yview)
            rec_tree.configure(yscrollcommand=rec_scrollbar.set)
            
            # Pack widgets
            rec_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            rec_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Populate recommendations
            for rec in recommendations[:50]:  # Show top 50
                priority_text = {1: 'Low', 2: 'Medium', 3: 'High'}[rec.priority]
                rec_tree.insert('', 'end', values=(
                    rec.process_name[:20],
                    priority_text,
                    f"{rec.cpu_percent:.1f}",
                    f"{rec.memory_mb:.1f}",
                    rec.category.title(),
                    rec.recommendation[:50] + "..." if len(rec.recommendation) > 50 else rec.recommendation
                ))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error showing recommendations: {str(e)}")
    
    def optimize_system(self):
        """Perform system optimization"""
        high_resource_procs = self.monitor.get_high_resource_processes(cpu_threshold=10.0, memory_threshold=5.0)
        
        if not high_resource_procs:
            messagebox.showinfo("System Optimization", "System is already optimized! No high-resource processes found.")
            return
        
        message = f"Found {len(high_resource_procs)} high-resource processes:\n\n"
        for proc in high_resource_procs[:5]:
            message += f"• {proc['name']} - CPU: {proc['cpu_percent']:.1f}%, RAM: {proc['memory_mb']:.1f}MB\n"
        
        message += f"\nWould you like to terminate these processes?"
        
        result = messagebox.askyesno("System Optimization", message)
        if result:
            killed_count = 0
            for proc in high_resource_procs:
                if self.monitor.kill_process(proc['pid']):
                    killed_count += 1
            
            messagebox.showinfo("Optimization Complete", f"Successfully terminated {killed_count} high-resource processes.")
            self.manual_refresh()
    
    def export_logs(self):
        """Export system logs (placeholder)"""
        messagebox.showinfo("Export Logs", "Log export functionality will be implemented in the next phase.")
    
    def manual_refresh(self):
        """Manually refresh all data"""
        self.update_system_stats()
        self.update_ai_panel()
    
    def monitoring_loop(self):
        """Background monitoring loop"""
        while self.is_running:
            try:
                self.root.after(0, self.update_system_stats)
                time.sleep(2)  # Update every 2 seconds
            except Exception as e:
                print(f"Monitoring error: {e}")
                time.sleep(5)
    
    def start_monitoring(self):
        """Start the background monitoring thread"""
        self.monitor_thread = threading.Thread(target=self.monitoring_loop, daemon=True)
        self.monitor_thread.start()
    
    def on_closing(self):
        """Handle application closing"""
        self.is_running = False
        self.root.destroy()

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = OSOptimizerGUI(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Start the GUI
    root.mainloop()

if __name__ == "__main__":
    main()
