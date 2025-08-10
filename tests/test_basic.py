"""
Simple working tests to verify pytest functionality
"""

import pytest
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


def test_python_environment():
    """Test that Python environment is working."""
    assert sys.version_info >= (3, 8)
    assert "venv" in sys.executable.lower()


def test_imports_work():
    """Test that our modules can be imported."""
    try:
        import config.settings
        import models.base_client
        import models.model_manager
        assert True
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")


def test_configuration_basic():
    """Test basic configuration functionality."""
    from config.settings import get_config
    
    config = get_config()
    assert config.app_name == "DeepSeek-Ollama Chat"
    assert config.app_version == "1.0.0"
    assert isinstance(config.debug, bool)


def test_chat_message():
    """Test ChatMessage creation."""
    from models.base_client import ChatMessage
    
    msg = ChatMessage(role="user", content="test")
    assert msg.role == "user"
    assert msg.content == "test"
    
    msg_dict = msg.to_dict()
    assert msg_dict["role"] == "user"
    assert msg_dict["content"] == "test"


def test_model_info():
    """Test ModelInfo creation."""
    from models.base_client import ModelInfo, ModelProvider
    
    model = ModelInfo(name="test", provider=ModelProvider.OLLAMA)
    assert model.name == "test"
    assert model.provider == ModelProvider.OLLAMA


@pytest.mark.asyncio
async def test_model_manager_creation():
    """Test model manager can be created."""
    from models.model_manager import ModelManager
    
    manager = ModelManager()
    assert manager is not None
    assert manager.clients == {}
    assert manager.active_client is None


def test_config_validation():
    """Test configuration validation."""
    from config.settings import get_config
    
    config = get_config()
    validation = config.validate_config()
    
    assert isinstance(validation, dict)
    assert "valid" in validation
    assert "issues" in validation
    assert "warnings" in validation
    assert isinstance(validation["valid"], bool)


def test_model_providers():
    """Test model provider enumeration."""
    from models.base_client import ModelProvider
    
    assert ModelProvider.DEEPSEEK.value == "deepseek"
    assert ModelProvider.OLLAMA.value == "ollama"


@pytest.mark.integration
def test_full_config_summary():
    """Test complete configuration summary."""
    from config.settings import get_config
    
    config = get_config()
    summary = config.get_summary()
    
    assert "app_name" in summary
    assert "providers" in summary
    assert "settings" in summary
    assert "deepseek" in summary["providers"]
    assert "ollama" in summary["providers"]
