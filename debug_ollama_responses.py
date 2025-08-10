#!/usr/bin/env python3
"""
Comprehensive test for Ollama response cleaning with debugging.
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from models.ollama_client import OllamaClient
from models.base_client import ChatMessage
from config.settings import get_config

async def test_raw_vs_cleaned_responses():
    """Test both raw and cleaned responses to see the difference."""
    print("Comprehensive Ollama Response Analysis")
    print("=" * 60)
    
    config = get_config()
    print(f"Configuration:")
    print(f"  - Clean reasoning tokens: {config.clean_reasoning_tokens}")
    print(f"  - Temperature: {config.temperature}")
    print(f"  - Max tokens: {config.max_tokens}")
    print()
    
    # Test with cleaning disabled first
    client1 = OllamaClient()
    
    try:
        await client1.initialize()
        print(f"Model: {client1.current_model}")
        print()
        
        # Test question
        test_message = [ChatMessage("user", "What is 2+2? Explain your answer.")]
        
        # Test 1: With all options disabled (raw response)
        print("1. RAW RESPONSE (no cleaning, no stop sequences):")
        print("-" * 50)
        
        raw_response = await client1.client.chat(
            model=client1.current_model,
            messages=[{"role": "user", "content": "What is 2+2? Explain your answer."}],
            options={"temperature": 0.7}  # Minimal options
        )
        
        raw_content = raw_response['message']['content']
        print(f"Length: {len(raw_content)} characters")
        print("Content:")
        print(raw_content)
        print()
        
        # Test 2: With stop sequences only
        print("2. WITH STOP SEQUENCES (no post-processing):")
        print("-" * 50)
        
        stop_response = await client1.client.chat(
            model=client1.current_model,
            messages=[{"role": "user", "content": "What is 2+2? Explain your answer."}],
            options={
                "temperature": 0.7,
                "stop": ["<think>", "</think>", "<thinking>", "</thinking>", "<reasoning>", "</reasoning>"]
            }
        )
        
        stop_content = stop_response['message']['content']
        print(f"Length: {len(stop_content)} characters")
        print("Content:")
        print(stop_content)
        print()
        
        # Test 3: Full cleaning pipeline
        print("3. FULL CLEANING (stop sequences + post-processing):")
        print("-" * 50)
        
        cleaned_response = await client1.chat(test_message)
        print(f"Length: {len(cleaned_response.content)} characters")
        print("Content:")
        print(cleaned_response.content)
        print()
        
        # Analysis
        print("ANALYSIS:")
        print("-" * 30)
        
        raw_has_tags = any(tag in raw_content.lower() for tag in ["<think>", "</think>", "<reasoning>", "</reasoning>"])
        stop_has_tags = any(tag in stop_content.lower() for tag in ["<think>", "</think>", "<reasoning>", "</reasoning>"])
        clean_has_tags = any(tag in cleaned_response.content.lower() for tag in ["<think>", "</think>", "<reasoning>", "</reasoning>"])
        
        print(f"Raw response has thinking tags: {raw_has_tags}")
        print(f"Stop sequences response has thinking tags: {stop_has_tags}")
        print(f"Cleaned response has thinking tags: {clean_has_tags}")
        print()
        
        if len(cleaned_response.content.strip()) == 0:
            print("WARNING: Cleaned response is empty!")
            print("This suggests the model only generated thinking content.")
            print("Recommendation: Use a different model or adjust the cleaning strategy.")
        elif len(cleaned_response.content) < 20:
            print("WARNING: Cleaned response is very short!")
            print("This might indicate over-aggressive cleaning.")
        else:
            print("SUCCESS: Cleaned response has meaningful content!")
        
        return True
        
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        await client1.close()

async def test_different_prompts():
    """Test with different prompt styles to find what works."""
    print("\nTesting Different Prompt Styles")
    print("=" * 40)
    
    client = OllamaClient()
    
    try:
        await client.initialize()
        
        prompts = [
            "What is 2+2?",  # Simple
            "What is the capital of France?",  # Factual
            "Explain photosynthesis briefly.",  # Explanatory
            "Tell me a short joke.",  # Creative
        ]
        
        for i, prompt in enumerate(prompts, 1):
            print(f"{i}. Testing: '{prompt}'")
            
            message = [ChatMessage("user", prompt)]
            response = await client.chat(message)
            
            print(f"   Response length: {len(response.content)} chars")
            if len(response.content) > 0:
                preview = response.content[:100].replace('\n', ' ')
                print(f"   Preview: {preview}...")
                print("   ✅ Got meaningful response")
            else:
                print("   ❌ Empty response")
            print()
        
    except Exception as e:
        print(f"Prompt testing failed: {e}")
    
    finally:
        await client.close()

async def main():
    """Run comprehensive response cleaning tests."""
    try:
        await test_raw_vs_cleaned_responses()
        await test_different_prompts()
        
        print("=" * 60)
        print("RECOMMENDATIONS:")
        print("1. If responses are empty: Try simpler prompts or different models")
        print("2. If still getting <think> tags: The model may use different tag formats")
        print("3. For best results: Use models trained for direct responses (not reasoning models)")
        print("4. Alternative: Set CLEAN_REASONING_TOKENS=False to see raw responses")
        
    except Exception as e:
        print(f"Tests failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
