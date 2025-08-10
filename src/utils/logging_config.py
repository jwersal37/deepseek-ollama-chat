"""
Logging configuration and utilities for DeepSeek-Ollama Chat Application
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from config.settings import get_config


class ChatAppLogger:
    """Enhanced logging for the chat application."""
    
    def __init__(self):
        """Initialize the logging system."""
        self.config = get_config()
        self.setup_logging()
        
    def setup_logging(self):
        """Setup comprehensive logging configuration."""
        # Create logs directory
        log_dir = Path(self.config.log_file_path).parent
        log_dir.mkdir(exist_ok=True)
        
        # Get log level
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        
        # Configure root logger
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[]  # We'll add our own handlers
        )
        
        # Get root logger
        root_logger = logging.getLogger()
        root_logger.handlers.clear()  # Clear existing handlers
        
        # Console handler (always present)
        console_handler = logging.StreamHandler(sys.stdout)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        console_handler.setLevel(log_level)
        root_logger.addHandler(console_handler)
        
        # File handler (if enabled)
        if self.config.log_to_file:
            file_handler = logging.handlers.RotatingFileHandler(
                self.config.log_file_path,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=5
            )
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            file_handler.setLevel(log_level)
            root_logger.addHandler(file_handler)
            
        # Create separate chat history logger if enabled
        if self.config.log_chat_history:
            self.setup_chat_logger()
            
        # Log startup
        logger = logging.getLogger(__name__)
        logger.info("=" * 60)
        logger.info(f"🚀 DeepSeek-Ollama Chat Application Started")
        logger.info(f"📅 Timestamp: {datetime.now().isoformat()}")
        logger.info(f"🔧 Log Level: {self.config.log_level}")
        logger.info(f"💾 File Logging: {'Enabled' if self.config.log_to_file else 'Disabled'}")
        logger.info(f"💬 Chat Logging: {'Enabled' if self.config.log_chat_history else 'Disabled'}")
        logger.info("=" * 60)
        
    def setup_chat_logger(self):
        """Setup separate logger for chat messages."""
        chat_log_path = Path(self.config.log_file_path).parent / "chat_history.log"
        
        chat_logger = logging.getLogger('chat_history')
        chat_logger.setLevel(logging.INFO)
        chat_logger.propagate = False  # Don't propagate to root logger
        
        # Chat file handler
        chat_handler = logging.handlers.RotatingFileHandler(
            chat_log_path,
            maxBytes=50*1024*1024,  # 50MB for chat logs
            backupCount=10
        )
        
        chat_formatter = logging.Formatter(
            '%(asctime)s - %(message)s'
        )
        chat_handler.setFormatter(chat_formatter)
        chat_logger.addHandler(chat_handler)
        
    @staticmethod
    def log_chat_message(role: str, content: str, model: Optional[str] = None, 
                        provider: Optional[str] = None, response_time: Optional[float] = None):
        """Log a chat message."""
        config = get_config()
        if not config.log_chat_history:
            return
            
        chat_logger = logging.getLogger('chat_history')
        
        # Build message info
        info_parts = [f"[{role.upper()}]"]
        if provider:
            info_parts.append(f"Provider: {provider}")
        if model:
            info_parts.append(f"Model: {model}")
        if response_time is not None:
            info_parts.append(f"Response Time: {response_time:.2f}s")
            
        info_str = " | ".join(info_parts)
        
        # Log the message (truncate if too long)
        content_preview = content[:200] + "..." if len(content) > 200 else content
        chat_logger.info(f"{info_str} - {content_preview}")
        
    @staticmethod
    def log_performance(operation: str, duration: float, details: Optional[dict] = None):
        """Log performance metrics."""
        logger = logging.getLogger('performance')
        
        msg = f"PERF {operation}: {duration:.3f}s"
        if details:
            detail_str = ", ".join([f"{k}={v}" for k, v in details.items()])
            msg += f" ({detail_str})"
            
        logger.info(msg)
        
    @staticmethod
    def log_provider_switch(from_provider: Optional[str], to_provider: str, 
                           from_model: Optional[str], to_model: str, success: bool):
        """Log provider/model switching."""
        logger = logging.getLogger('provider')
        
        switch_info = f"SWITCH Provider: {from_provider or 'None'} -> {to_provider}"
        model_info = f"Model: {from_model or 'None'} -> {to_model}"
        status = "SUCCESS" if success else "FAILED"
        
        logger.info(f"{switch_info} | {model_info} | {status}")
        
    @staticmethod
    def log_error_with_context(error: Exception, context: dict):
        """Log error with additional context."""
        logger = logging.getLogger('error')
        
        context_str = ", ".join([f"{k}={v}" for k, v in context.items()])
        logger.error(f"ERROR {type(error).__name__}: {error} | Context: {context_str}")
        
    @staticmethod
    def log_user_action(action: str, details: Optional[dict] = None):
        """Log user interactions."""
        logger = logging.getLogger('user_action')
        
        msg = f"USER ACTION: {action}"
        if details:
            detail_str = ", ".join([f"{k}={v}" for k, v in details.items()])
            msg += f" ({detail_str})"
            
        logger.info(msg)


# Global logger instance
_app_logger = None

def get_app_logger() -> ChatAppLogger:
    """Get the global app logger instance."""
    global _app_logger
    if _app_logger is None:
        _app_logger = ChatAppLogger()
    return _app_logger

def setup_logging():
    """Initialize application logging."""
    get_app_logger()

# Convenience functions for logging
def log_chat(role: str, content: str, **kwargs):
    """Log a chat message."""
    ChatAppLogger.log_chat_message(role, content, **kwargs)

def log_performance(operation: str, duration: float, **kwargs):
    """Log performance metrics."""
    ChatAppLogger.log_performance(operation, duration, kwargs)

def log_provider_switch(from_provider: Optional[str], to_provider: str, 
                       from_model: Optional[str], to_model: str, success: bool):
    """Log provider switching."""
    ChatAppLogger.log_provider_switch(from_provider, to_provider, from_model, to_model, success)

def log_error(error: Exception, **context):
    """Log error with context."""
    ChatAppLogger.log_error_with_context(error, context)

def log_user_action(action: str, **details):
    """Log user action."""
    ChatAppLogger.log_user_action(action, details)
