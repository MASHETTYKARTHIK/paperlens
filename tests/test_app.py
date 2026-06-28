import pytest
import os
import sys

# Ensure app can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_app_imports():
    """Smoke test to ensure the main app file can be imported without errors."""
    try:
        # We can't easily test streamlit app logic directly without Streamlit test framework,
        # but we can ensure it doesn't crash on import.
        import app
        assert app is not None
    except ImportError as e:
        pytest.fail(f"Failed to import app: {e}")
