"""
Comprehensive tests for configuration management system
"""

import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, mock_open

from config.settings import Config, get_config, reload_config


class TestConfig:
    """Test configuration management."""
    
    def test_config_initialization(self):
        """Test basic configuration initialization."""
        config = Config()
        assert config.app_name == "DeepSeek-Ollama Chat"
        assert config.app_version == "1.0.0"
        assert isinstance(config.debug, bool)
    
    def test_config_with_custom_env_file(self):
        """Test configuration with custom environment file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("APP_NAME=Test App\n")
            f.write("APP_VERSION=2.0.0\n")
            f.write("DEBUG=True\n")
            env_file = f.name
        
        try:
            config = Config(env_file=env_file)
            assert config.app_name == "Test App"
            assert config.app_version == "2.0.0"
            assert config.debug is True
        finally:
            os.unlink(env_file)
    
    def test_deepseek_configuration(self):
        """Test DeepSeek-specific configuration."""
        config = Config()
        
        # Test with environment variable set
        assert config.deepseek_api_key == "test_api_key_12345"
        assert config.deepseek_base_url == "https://api.deepseek.com"
    
    def test_ollama_configuration(self):
        """Test Ollama-specific configuration."""
        config = Config()
        
        assert config.ollama_host == "http://localhost:11434"
        assert config.ollama_default_model == "llama2"
    
    def test_chat_settings(self):
        """Test chat-related settings."""
        config = Config()
        
        assert config.max_chat_history == 50  # From test env
        assert config.auto_save_interval == 30
        assert config.default_theme in ["light", "dark"]
    
    def test_model_settings(self):
        """Test model-related settings."""
        config = Config()
        
        assert config.default_provider in ["ollama", "deepseek"]
        assert config.request_timeout == 10  # From test env
        assert config.max_tokens > 0
    
    def test_config_validation_success(self):
        """Test successful configuration validation."""
        config = Config()
        validation = config.validate_config()
        
        assert isinstance(validation, dict)
        assert "valid" in validation
        assert "issues" in validation
        assert "warnings" in validation
        assert "deepseek_available" in validation
        assert "ollama_configured" in validation
        
        # Should be valid with test environment
        assert validation["valid"] is True
        assert validation["deepseek_available"] is True
        assert validation["ollama_configured"] is True
    
    @patch.dict(os.environ, {"MAX_CHAT_HISTORY": "invalid"})
    def test_config_validation_invalid_numbers(self):
        """Test validation with invalid numeric values."""
        config = Config()
        validation = config.validate_config()
        
        assert validation["valid"] is False
        assert len(validation["issues"]) > 0
        assert any("MAX_CHAT_HISTORY" in issue for issue in validation["issues"])
    
    @patch.dict(os.environ, {"DEFAULT_PROVIDER": "invalid_provider"})
    def test_config_validation_invalid_provider(self):
        """Test validation with invalid provider."""
        config = Config()
        validation = config.validate_config()
        
        assert validation["valid"] is False
        assert any("DEFAULT_PROVIDER" in issue for issue in validation["issues"])
    
    @patch.dict(os.environ, {"DEEPSEEK_API_KEY": ""})
    def test_config_validation_missing_api_key(self):
        """Test validation with missing API key."""
        config = Config()
        validation = config.validate_config()
        
        # Should still be valid but with warnings
        assert validation["deepseek_available"] is False
        assert any("DeepSeek API key" in warning for warning in validation["warnings"])
    
    def test_config_summary(self):
        """Test configuration summary generation."""
        config = Config()
        summary = config.get_summary()
        
        assert isinstance(summary, dict)
        assert "app_name" in summary
        assert "app_version" in summary
        assert "debug_mode" in summary
        assert "providers" in summary
        assert "settings" in summary
        
        # Check provider information
        assert "deepseek" in summary["providers"]
        assert "ollama" in summary["providers"]
        assert "configured" in summary["providers"]["deepseek"]
        assert "configured" in summary["providers"]["ollama"]
    
    def test_global_config_functions(self):
        """Test global configuration functions."""
        # Test get_config
        config1 = get_config()
        config2 = get_config()
        assert config1 is config2  # Should return same instance
        
        # Test reload_config
        config3 = reload_config()
        assert config3 is not config1  # Should create new instance
        assert isinstance(config3, Config)


class TestConfigEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_config_with_nonexistent_env_file(self):
        """Test configuration with non-existent environment file."""
        config = Config(env_file="/nonexistent/path/file.env")
        # Should not crash and should use defaults
        assert config.app_name == "DeepSeek-Ollama Chat"
    
    def test_config_with_malformed_env_file(self):
        """Test configuration with malformed environment file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("INVALID_LINE_WITHOUT_EQUALS\n")
            f.write("=INVALID_LINE_STARTING_WITH_EQUALS\n")
            f.write("VALID_LINE=value\n")
            env_file = f.name
        
        try:
            config = Config(env_file=env_file)
            # Should not crash and should handle valid lines
            assert isinstance(config.app_name, str)
        finally:
            os.unlink(env_file)
    
    @patch.dict(os.environ, {}, clear=True)
    def test_config_with_no_environment(self):
        """Test configuration with completely empty environment."""
        config = Config()
        
        # Should use all defaults
        assert config.app_name == "DeepSeek-Ollama Chat"
        assert config.app_version == "1.0.0"
        assert config.debug is False
        assert config.deepseek_api_key is None
        assert config.ollama_host == "http://localhost:11434"
    
    def test_config_type_conversions(self):
        """Test proper type conversions."""
        with patch.dict(os.environ, {
            "DEBUG": "true",
            "MAX_CHAT_HISTORY": "100",
            "REQUEST_TIMEOUT": "30"
        }):
            config = Config()
            
            assert isinstance(config.debug, bool)
            assert config.debug is True
            assert isinstance(config.max_chat_history, int)
            assert config.max_chat_history == 100
            assert isinstance(config.request_timeout, int)
            assert config.request_timeout == 30
    
    def test_config_boolean_variations(self):
        """Test various boolean value formats."""
        test_cases = [
            ("true", True),
            ("True", True),
            ("TRUE", True),
            ("1", True),
            ("yes", True),
            ("false", False),
            ("False", False),
            ("FALSE", False),
            ("0", False),
            ("no", False),
            ("anything_else", False)
        ]
        
        for env_value, expected in test_cases:
            with patch.dict(os.environ, {"DEBUG": env_value}):
                config = Config()
                assert config.debug is expected, f"Failed for {env_value}"


@pytest.mark.integration
class TestConfigIntegration:
    """Integration tests for configuration system."""
    
    def test_config_loads_from_env_example(self):
        """Test that configuration can load from .env.example."""
        # This tests the actual file in the project
        config = Config()
        
        # Should have loaded something from .env.example
        assert config.app_name is not None
        assert config.deepseek_base_url is not None
        assert config.ollama_host is not None
    
    def test_config_validation_comprehensive(self):
        """Comprehensive validation test."""
        config = Config()
        validation = config.validate_config()
        
        # Should always have these keys
        required_keys = ["valid", "issues", "warnings", "deepseek_available", "ollama_configured"]
        for key in required_keys:
            assert key in validation
        
        # Issues should be a list
        assert isinstance(validation["issues"], list)
        assert isinstance(validation["warnings"], list)
    
    def test_config_thread_safety(self):
        """Test configuration access from multiple threads."""
        import threading
        import time
        
        results = []
        
        def get_config_multiple_times():
            for _ in range(10):
                config = get_config()
                results.append(id(config))
                time.sleep(0.01)
        
        threads = [threading.Thread(target=get_config_multiple_times) for _ in range(3)]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # All should be the same instance (same id)
        assert len(set(results)) == 1
