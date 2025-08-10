"""
Test configuration for the test suite
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path for testing
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Test environment variables
os.environ["DEBUG"] = "True"
os.environ["DEEPSEEK_API_KEY"] = "test_api_key_12345"
os.environ["OLLAMA_HOST"] = "http://localhost:11434"
os.environ["MAX_CHAT_HISTORY"] = "50"
os.environ["REQUEST_TIMEOUT"] = "10"
