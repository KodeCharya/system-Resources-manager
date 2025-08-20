#!/usr/bin/env python3
"""
Main launcher for the  -Powered OS Optimizer
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from gui_dashboard import main
    print("Starting  -Powered OS Optimizer...")
    main()
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Please ensure all required packages are installed:")
    print("pip install psutil")
    sys.exit(1)
except Exception as e:
    print(f"Error starting application: {e}")
    sys.exit(1)
