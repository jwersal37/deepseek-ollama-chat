"""
Configuration management for DeepSeek-Ollama Chat Application

This module handles loading and managing application settings from
environment variables and configuration files.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

class Config:
    """Application configuration manager."""
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize configuration.
        
        Args:
            env_file: Optional path to .env file. If None, searches for .env in project root.
        """
        self.project_root = Path(__file__).parent.parent.parent
        if env_file:
            self.env_file = Path(env_file)
        else:
            self.env_file = self.project_root / ".env"
        self.load_environment()
        
    def load_environment(self) -> None:
        """Load environment variables from .env file."""
        # Try to load from .env file
        if self.env_file.exists():
            load_dotenv(self.env_file)
            logging.info(f"Loaded environment from {self.env_file}")
        else:
            # Fall back to .env.example for defaults
            env_example = self.project_root / ".env.example"
            if env_example.exists():
                load_dotenv(env_example)
                logging.info(f"Loaded environment defaults from {env_example}")
            else:
                logging.warning("No environment file found, using system environment only")
    
    # DeepSeek Configuration
    @property
    def deepseek_api_key(self) -> Optional[str]:
        """DeepSeek API key."""
        return os.getenv("DEEPSEEK_API_KEY")
    
    @property
    def deepseek_base_url(self) -> str:
        """DeepSeek API base URL."""
        return os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    
    # Ollama Configuration
    @property
    def ollama_host(self) -> str:
        """Ollama server host URL."""
        return os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    @property
    def ollama_default_model(self) -> str:
        """Default Ollama model."""
        return os.getenv("OLLAMA_DEFAULT_MODEL", "llama2")
    
    # Application Settings
    @property
    def app_name(self) -> str:
        """Application name."""
        return os.getenv("APP_NAME", "DeepSeek-Ollama Chat")
    
    @property
    def app_version(self) -> str:
        """Application version."""
        return os.getenv("APP_VERSION", "1.0.0")
    
    @property
    def debug(self) -> bool:
        """Debug mode flag."""
        return os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
    
    @property
    def log_level(self) -> str:
        """Logging level."""
        return os.getenv("LOG_LEVEL", "INFO" if not self.debug else "DEBUG")
    
    @property
    def log_to_file(self) -> bool:
        """Whether to log to file."""
        return os.getenv("LOG_TO_FILE", "True").lower() in ("true", "1", "yes")
    
    @property
    def log_file_path(self) -> str:
        """Log file path."""
        return os.getenv("LOG_FILE_PATH", str(self.project_root / "logs" / "chat_app.log"))
    
    @property
    def log_chat_history(self) -> bool:
        """Whether to log chat messages (privacy setting)."""
        return os.getenv("LOG_CHAT_HISTORY", "True").lower() in ("true", "1", "yes")
    
    # Chat Settings
    @property
    def max_chat_history(self) -> int:
        """Maximum number of chat messages to keep in history."""
        return int(os.getenv("MAX_CHAT_HISTORY", "100"))
    
    @property
    def auto_save_interval(self) -> int:
        """Auto-save interval in seconds."""
        return int(os.getenv("AUTO_SAVE_INTERVAL", "30"))
    
    @property
    def default_theme(self) -> str:
        """Default UI theme (Light/Dark)."""
        theme = os.getenv("DEFAULT_THEME", "light").lower()
        # Convert to proper case for our theme system
        return "Light" if theme == "light" else "Dark" if theme == "dark" else "Light"
    
    @property
    def theme_config_path(self) -> Path:
        """Path to theme configuration file."""
        return self.project_root / "logs" / "theme_config.json"
    
    # Model Settings
    @property
    def default_provider(self) -> str:
        """Default AI provider (ollama/deepseek)."""
        return os.getenv("DEFAULT_PROVIDER", "ollama")
    
    @property
    def request_timeout(self) -> int:
        """Request timeout in seconds."""
        return int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    @property
    def max_tokens(self) -> int:
        """Maximum tokens for AI responses."""
        return int(os.getenv("MAX_TOKENS", "4096"))
    
    @property
    def temperature(self) -> float:
        """Temperature for AI responses (0.0-2.0)."""
        return float(os.getenv("TEMPERATURE", "0.7"))
    
    @property
    def clean_reasoning_tokens(self) -> bool:
        """Whether to clean reasoning tokens from responses."""
        return os.getenv("CLEAN_REASONING_TOKENS", "True").lower() in ("true", "1", "yes")
    
    def validate_config(self) -> Dict[str, Any]:
        """
        Validate configuration and return validation results.
        
        Returns:
            Dict with validation status and any issues found.
        """
        issues = []
        warnings = []
        
        # Check DeepSeek configuration
        if not self.deepseek_api_key:
            warnings.append("DeepSeek API key not configured - DeepSeek features will be disabled")
        
        # Check Ollama configuration
        if not self.ollama_host:
            issues.append("Ollama host not configured")
        
        # Check numeric values
        try:
            if self.max_chat_history <= 0:
                issues.append("MAX_CHAT_HISTORY must be positive")
        except ValueError:
            issues.append("MAX_CHAT_HISTORY must be a valid number")
        
        try:
            if self.request_timeout <= 0:
                issues.append("REQUEST_TIMEOUT must be positive")
        except ValueError:
            issues.append("REQUEST_TIMEOUT must be a valid number")
        
        # Check valid choices
        if self.default_provider not in ["ollama", "deepseek"]:
            issues.append("DEFAULT_PROVIDER must be 'ollama' or 'deepseek'")
        
        if self.default_theme not in ["Light", "Dark"]:
            warnings.append("DEFAULT_THEME should be 'light' or 'dark', falling back to 'Light'")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "deepseek_available": bool(self.deepseek_api_key),
            "ollama_configured": bool(self.ollama_host)
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """Get configuration summary for display."""
        return {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "debug_mode": self.debug,
            "providers": {
                "deepseek": {
                    "configured": bool(self.deepseek_api_key),
                    "base_url": self.deepseek_base_url
                },
                "ollama": {
                    "configured": bool(self.ollama_host),
                    "host": self.ollama_host,
                    "default_model": self.ollama_default_model
                }
            },
            "settings": {
                "default_provider": self.default_provider,
                "max_chat_history": self.max_chat_history,
                "auto_save_interval": self.auto_save_interval,
                "default_theme": self.default_theme,
                "request_timeout": self.request_timeout,
                "max_tokens": self.max_tokens
            }
        }

# Global configuration instance
config = Config()

def get_config() -> Config:
    """Get the global configuration instance."""
    return config

def reload_config() -> Config:
    """Reload configuration from environment."""
    global config
    config = Config()
    return config
