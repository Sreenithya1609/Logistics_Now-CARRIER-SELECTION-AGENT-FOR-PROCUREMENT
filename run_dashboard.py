"""
Script to run the Carrier Selection Agent Streamlit dashboard.

Usage:
    python run_dashboard.py
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Run Streamlit
if __name__ == "__main__":
    import streamlit.web.cli as stcli
    
    dashboard_path = project_root / "src" / "dashboard" / "procurement_app.py"
    
    sys.argv = [
        "streamlit",
        "run",
        str(dashboard_path),
        "--server.port=8501",
        "--server.address=localhost",
    ]
    
    sys.exit(stcli.main())
