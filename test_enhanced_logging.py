#!/usr/bin/env python3
"""
Test script for enhanced logging functionality in DeepSeek-Ollama Chat.

This script tests the new logging system integration with the GUI and model manager.
"""

import sys
import asyncio
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from config.settings import get_config
from utils.logging_config import setup_logging, log_chat, log_performance, log_provider_switch, log_user_action, log_error
from models.model_manager import get_model_manager
from models.base_client import ModelProvider


def test_basic_logging():
    """Test basic logging functionality."""
    print("Testing basic logging setup...")
    
    # Setup logging
    setup_logging()
    
    # Test different log types
    log_user_action("Test Started", test_type="enhanced_logging")
    log_chat("user", "Hello, test message!")
    log_chat("assistant", "This is a test response", response_time=1.5, provider="test")
    
    # Test performance logging
    log_performance("Test Operation", 2.3, 
                   provider="test_provider",
                   model="test_model",
                   response_length=100,
                   history_length=5)
    
    # Test provider switch logging
    log_provider_switch(None, "deepseek", None, "deepseek-chat", True)
    log_provider_switch("deepseek", "ollama", "deepseek-chat", "llama3.2", True)
    
    # Test error logging
    try:
        raise ValueError("This is a test error")
    except Exception as e:
        log_error(e, operation="test_operation", provider="test_provider")
    
    print("Basic logging tests completed")


async def test_model_manager_logging():
    """Test logging integration with model manager."""
    print("Testing model manager logging integration...")
    
    config = get_config()
    model_manager = get_model_manager()
    
    start_time = time.time()
    
    try:
        # Test initialization logging
        print("  Testing initialization logging...")
        init_results = await model_manager.initialize()
        
        init_time = time.time() - start_time
        log_performance("Model Manager Initialization", init_time,
                       providers_tested=len(init_results),
                       successful_providers=sum(init_results.values()))
        
        for provider, success in init_results.items():
            if success:
                log_user_action("Provider Initialized Successfully", provider=provider.value)
            else:
                log_error(Exception(f"Provider initialization failed: {provider.value}"),
                         operation="provider_init", provider=provider.value)
        
        # Test provider switching if any provider is available
        available_providers = model_manager.get_available_providers()
        if available_providers:
            provider = available_providers[0]
            print(f"  Testing provider switch to {provider.value}...")
            
            switch_start = time.time()
            success = await model_manager.switch_provider(provider.value)
            switch_time = time.time() - switch_start
            
            log_provider_switch(None, provider.value, None, 
                               model_manager.get_current_model() or "unknown", success)
            log_performance("Provider Switch", switch_time, 
                           provider=provider.value, success=success)
            
            if success:
                log_user_action("Provider Switch Successful", 
                               provider=provider.value,
                               model=model_manager.get_current_model())
            else:
                log_error(Exception("Provider switch failed"),
                         operation="provider_switch", provider=provider.value)
        
        print("Model manager logging integration tests completed")
        
    except Exception as e:
        log_error(e, operation="test_model_manager_logging")
        print(f"Model manager test failed: {e}")


def test_logging_configuration():
    """Test logging configuration from settings."""
    print("Testing logging configuration...")
    
    config = get_config()
    
    print(f"  Log Level: {config.log_level}")
    print(f"  Log to File: {config.log_to_file}")
    print(f"  Log File Path: {config.log_file_path}")
    print(f"  Log Chat History: {config.log_chat_history}")
    
    # Test that settings are properly loaded
    assert hasattr(config, 'log_level'), "log_level property missing"
    assert hasattr(config, 'log_to_file'), "log_to_file property missing"
    assert hasattr(config, 'log_file_path'), "log_file_path property missing"
    assert hasattr(config, 'log_chat_history'), "log_chat_history property missing"
    
    print("Logging configuration tests completed")


def test_performance_logging():
    """Test performance logging with realistic scenarios."""
    print("Testing performance logging scenarios...")
    
    # Simulate chat response timing
    start_time = time.time()
    time.sleep(0.1)  # Simulate processing
    response_time = time.time() - start_time
    
    log_performance("Simulated Chat Response", response_time,
                   provider="test_provider",
                   model="test_model",
                   message_length=50,
                   response_length=200,
                   history_length=10)
    
    # Simulate initialization timing
    start_time = time.time()
    time.sleep(0.05)  # Simulate initialization
    init_time = time.time() - start_time
    
    log_performance("Simulated Initialization", init_time,
                   components_loaded=5,
                   providers_tested=2)
    
    # Simulate provider switch timing
    start_time = time.time()
    time.sleep(0.02)  # Simulate switch
    switch_time = time.time() - start_time
    
    log_performance("Simulated Provider Switch", switch_time,
                   from_provider="deepseek",
                   to_provider="ollama",
                   success=True)
    
    print("Performance logging tests completed")


def test_user_action_logging():
    """Test user action logging."""
    print("Testing user action logging...")
    
    # Simulate various user actions
    log_user_action("Application Started", 
                   theme="dark", 
                   default_provider="deepseek")
    
    log_user_action("Message Sent",
                   provider="deepseek",
                   model="deepseek-chat",
                   message_length=42)
    
    log_user_action("Provider Switched",
                   from_provider="deepseek",
                   to_provider="ollama",
                   reason="user_preference")
    
    log_user_action("Settings Changed",
                   section="logging",
                   log_level="DEBUG",
                   log_to_file=True)
    
    log_user_action("Application Closed",
                   session_duration=1200,
                   messages_sent=15)
    
    print("User action logging tests completed")


async def main():
    """Run all logging tests."""
    print("Starting Enhanced Logging Tests")
    print("=" * 50)
    
    try:
        # Test basic logging functionality
        test_basic_logging()
        print()
        
        # Test logging configuration
        test_logging_configuration()
        print()
        
        # Test performance logging
        test_performance_logging()
        print()
        
        # Test user action logging
        test_user_action_logging()
        print()
        
        # Test model manager integration (requires async)
        await test_model_manager_logging()
        print()
        
        print("=" * 50)
        print("All logging tests completed successfully!")
        print()
        print("Check the logs directory for generated log files:")
        print("  - app.log (main application log)")
        print("  - chat_history.log (chat conversations)")
        print("  - performance.log (timing metrics)")
        print("  - errors.log (error tracking)")
        print("  - user_actions.log (user interaction tracking)")
        
    except Exception as e:
        print(f"Tests failed: {e}")
        log_error(e, operation="test_suite")
        return False
    
    return True


if __name__ == "__main__":
    print("DeepSeek-Ollama Chat - Enhanced Logging Test Suite")
    print("This test verifies the new logging system integration.")
    print()
    
    # Run the tests
    success = asyncio.run(main())
    
    sys.exit(0 if success else 1)
