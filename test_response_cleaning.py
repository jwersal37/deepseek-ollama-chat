#!/usr/bin/env python3
"""
Test script for Ollama reasoning token cleaning functionality.

This script tests the enhanced Ollama client that filters out <think> </think> tags
to provide cleaner responses similar to DeepSeek API.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from models.ollama_client import OllamaClient
from models.base_client import ChatMessage
from config.settings import get_config

async def test_ollama_response_cleaning():
    """Test Ollama response cleaning functionality."""
    print("Testing Ollama Response Cleaning")
    print("=" * 50)
    
    config = get_config()
    print(f"Clean reasoning tokens enabled: {config.clean_reasoning_tokens}")
    print(f"Temperature setting: {config.temperature}")
    print()
    
    # Initialize Ollama client
    print("Initializing Ollama client...")
    client = OllamaClient()
    
    try:
        # Test connectivity
        success = await client.initialize()
        if not success:
            print("Failed to initialize Ollama client")
            print("Make sure Ollama is running and accessible")
            return False
        
        print(f"Connected to Ollama at {client.host}")
        print(f"Current model: {client.current_model}")
        print()
        
        # Test basic response
        print("Testing response cleaning with a simple question...")
        test_messages = [
            ChatMessage("user", "What is 2+2? Please show your thinking process.")
        ]
        
        print("Sending request...")
        response = await client.chat(test_messages)
        
        print("Response received:")
        print("─" * 40)
        print(response.content)
        print("─" * 40)
        print()
        
        # Check if response contains thinking tags
        thinking_indicators = ["<think>", "</think>", "<thinking>", "</thinking>", "<reasoning>", "</reasoning>"]
        has_thinking_tags = any(tag in response.content.lower() for tag in thinking_indicators)
        
        if has_thinking_tags:
            print("Response still contains thinking tags")
            print("This might indicate:")
            print("   - The model generates thinking tags in a different format")
            print("   - The stop sequences need adjustment")
            print("   - The model doesn't respect stop sequences")
        else:
            print("Response is clean - no thinking tags detected!")
        
        return not has_thinking_tags
        
    except Exception as e:
        print(f"Test failed: {e}")
        return False
    
    finally:
        await client.close()

async def main():
    """Run Ollama response cleaning test."""
    print("Ollama Response Cleaning Test Suite")
    print("This tests the fix for <think> </think> tag filtering")
    print()
    
    try:
        # Test basic functionality
        success = await test_ollama_response_cleaning()
        
        print("=" * 50)
        if success:
            print("Response cleaning is working!")
            print("Your Ollama responses should now be as clean as DeepSeek API responses")
        else:
            print("Response cleaning needs adjustment")
            print("You may need to:")
            print("   1. Update your model (some models generate different tag formats)")
            print("   2. Add custom stop sequences for your specific model")
            print("   3. Check if the model supports stop sequences")
        
        return success
        
    except Exception as e:
        print(f"Tests failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
