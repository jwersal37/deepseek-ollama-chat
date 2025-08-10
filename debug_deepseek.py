#!/usr/bin/env python3
"""
Debug DeepSeek client specifically
"""
import sys
import asyncio
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def debug_deepseek():
    print("🔍 DEBUGGING DEEPSEEK CLIENT")
    print("=" * 40)
    
    try:
        # Test config first
        from config.settings import get_config
        config = get_config()
        
        print(f"API Key: {config.deepseek_api_key[:10]}...{config.deepseek_api_key[-4:]}")
        print(f"Base URL: {config.deepseek_base_url}")
        
        # Test DeepSeek client step by step
        from models.deepseek_client import DeepSeekClient
        
        print("\n1️⃣ Creating DeepSeekClient...")
        client = DeepSeekClient()
        print("✅ Client created")
        
        print("\n2️⃣ Testing initialization...")
        try:
            result = await client.initialize()
            print(f"Initialize result: {result}")
        except Exception as e:
            print(f"❌ Initialize failed: {e}")
            print("Error details:")
            import traceback
            traceback.print_exc()
        
        print("\n3️⃣ Testing health check...")
        try:
            health = await client.health_check()
            print(f"Health result: {health}")
        except Exception as e:
            print(f"❌ Health check failed: {e}")
        
        print("\n4️⃣ Testing model listing...")
        try:
            models = await client.list_models()
            print(f"Models: {len(models)} found")
            for model in models:
                print(f"  • {model.name}")
        except Exception as e:
            print(f"❌ Model listing failed: {e}")
        
        # Test a direct API call
        print("\n5️⃣ Testing direct API call...")
        try:
            import aiohttp
            
            headers = {
                'Authorization': f'Bearer {config.deepseek_api_key}',
                'Content-Type': 'application/json'
            }
            
            # Simple test to models endpoint
            async with aiohttp.ClientSession() as session:
                url = f"{config.deepseek_base_url}/models"
                print(f"Testing URL: {url}")
                
                async with session.get(url, headers=headers) as response:
                    print(f"Response status: {response.status}")
                    if response.status == 200:
                        data = await response.json()
                        print(f"Response data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                    else:
                        text = await response.text()
                        print(f"Error response: {text[:200]}")
                        
        except Exception as e:
            print(f"❌ Direct API call failed: {e}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_deepseek())
