"""
AI-Powered Business Intelligence Platform
Main application entry point.
"""

import sys
import os
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    """Main application entry point."""
    print("AI-Powered Business Intelligence Platform")
    print("=" * 50)
    
    try:
        from apps.dashboard.main import main as run_dashboard
        run_dashboard()
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please ensure all dependencies are installed:")
        print("pip install -r requirements.txt")
        sys.exit(1)
        
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
