#!/usr/bin/env python3
"""
Debug DeepSeek health check specifically
"""
import sys
import asyncio
import aiohttp
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def debug_deepseek_health():
    print("🔍 DEBUGGING DEEPSEEK HEALTH CHECK")
    print("=" * 45)
    
    try:
        from config.settings import get_config
        config = get_config()
        
        print(f"API Key: {config.deepseek_api_key[:10]}...{config.deepseek_api_key[-4:]}")
        print(f"Base URL: {config.deepseek_base_url}")
        
        # Test the exact same request as health check
        headers = {
            "Authorization": f"Bearer {config.deepseek_api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"{config.app_name}/{config.app_version}"
        }
        
        test_messages = [{"role": "user", "content": "Hello"}]
        payload = {
            "model": "deepseek-chat",
            "messages": test_messages,
            "max_tokens": 1
        }
        
        print("\n1️⃣ Testing models endpoint...")
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{config.deepseek_base_url}/models", headers=headers) as response:
                print(f"   Status: {response.status}")
                if response.status == 200:
                    data = await response.json()
                    models = data.get('data', [])
                    print(f"   Found {len(models)} models")
                    for model in models[:3]:  # Show first 3
                        print(f"     • {model.get('id', 'unknown')}")
                else:
                    text = await response.text()
                    print(f"   Error: {text[:200]}")
        
        print("\n2️⃣ Testing chat completions endpoint...")
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    f"{config.deepseek_base_url}/chat/completions", 
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    print(f"   Status: {response.status}")
                    
                    if response.status == 200:
                        data = await response.json()
                        print("   ✅ Chat completions working!")
                        if 'choices' in data and data['choices']:
                            content = data['choices'][0].get('message', {}).get('content', '')
                            print(f"   Response: {content[:50]}...")
                    else:
                        text = await response.text()
                        print(f"   ❌ Error response: {text[:300]}")
                        
            except asyncio.TimeoutError:
                print("   ❌ Request timed out")
            except Exception as e:
                print(f"   ❌ Request failed: {e}")
        
        print("\n3️⃣ Testing with DeepSeek client...")
        from models.deepseek_client import DeepSeekClient
        
        client = DeepSeekClient()
        
        # Create session manually
        client.session = aiohttp.ClientSession(
            headers=headers,
            timeout=aiohttp.ClientTimeout(total=config.request_timeout)
        )
        
        # Test health check
        health = await client.health_check()
        print(f"   Health check result: {health}")
        
        await client.session.close()
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_deepseek_health())
