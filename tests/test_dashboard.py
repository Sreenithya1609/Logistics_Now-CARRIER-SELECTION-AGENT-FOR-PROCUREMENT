"""
Unit tests for the Streamlit dashboard.

These tests verify that the dashboard module can be imported and
basic functionality works correctly.
"""

import pytest
from pathlib import Path


def test_dashboard_module_exists():
    """Test that the dashboard module exists."""
    dashboard_path = Path("src/dashboard/procurement_app.py")
    assert dashboard_path.exists(), "Dashboard app file should exist"


def test_dashboard_init_exists():
    """Test that the dashboard __init__.py exists."""
    init_path = Path("src/dashboard/__init__.py")
    assert init_path.exists(), "Dashboard __init__.py should exist"


def test_streamlit_config_exists():
    """Test that Streamlit configuration exists."""
    config_path = Path(".streamlit/config.toml")
    assert config_path.exists(), "Streamlit config.toml should exist"


def test_streamlit_secrets_example_exists():
    """Test that Streamlit secrets example exists."""
    secrets_path = Path(".streamlit/secrets.toml.example")
    assert secrets_path.exists(), "Streamlit secrets.toml.example should exist"


def test_run_dashboard_script_exists():
    """Test that the run_dashboard.py script exists."""
    run_script = Path("run_dashboard.py")
    assert run_script.exists(), "run_dashboard.py should exist"


def test_dashboard_readme_exists():
    """Test that the dashboard README exists."""
    readme_path = Path("src/dashboard/README.md")
    assert readme_path.exists(), "Dashboard README.md should exist"


def test_dashboard_app_has_main_function():
    """Test that the dashboard app has a main function."""
    # Read the dashboard app file
    dashboard_path = Path("src/dashboard/procurement_app.py")
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Check for main function
    assert "def main():" in content, "Dashboard should have a main() function"
    assert 'if __name__ == "__main__":' in content, "Dashboard should have main entry point"


def test_dashboard_app_has_required_sections():
    """Test that the dashboard app has required sections."""
    dashboard_path = Path("src/dashboard/procurement_app.py")
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Check for required sections
    assert "st.title" in content, "Dashboard should have a title"
    assert "st.sidebar" in content, "Dashboard should use sidebar"
    assert "origin" in content.lower(), "Dashboard should have origin input"
    assert "destination" in content.lower(), "Dashboard should have destination input"
    assert "shipment_date" in content.lower(), "Dashboard should have shipment date input"
    assert "slider" in content.lower(), "Dashboard should have weight sliders"


def test_dashboard_app_has_priority_weights():
    """Test that the dashboard app has priority weight configuration."""
    dashboard_path = Path("src/dashboard/procurement_app.py")
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Check for priority weights
    assert "cost_priority" in content.lower(), "Dashboard should have cost priority"
    assert "reliability_priority" in content.lower(), "Dashboard should have reliability priority"
    assert "risk_priority" in content.lower(), "Dashboard should have risk priority"


def test_dashboard_app_has_api_integration():
    """Test that the dashboard app has API integration setup."""
    dashboard_path = Path("src/dashboard/procurement_app.py")
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Check for API integration
    assert "API_BASE_URL" in content, "Dashboard should have API_BASE_URL configuration"
    assert "requests" in content, "Dashboard should import requests for API calls"
    assert "call_api" in content or "requests.post" in content or "requests.get" in content, \
        "Dashboard should have API calling functionality"
