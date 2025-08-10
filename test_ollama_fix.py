#!/usr/bin/env python3
"""
Test the fixed Ollama client
"""
import sys
import asyncio
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def test_ollama_fix():
    print("🔧 Testing fixed Ollama client...")
    
    try:
        from models.ollama_client import OllamaClient
        
        # Create client
        client = OllamaClient()
        print("✅ OllamaClient created")
        
        # Initialize
        success = await client.initialize()
        print(f"🚀 Initialization: {'✅ Success' if success else '❌ Failed'}")
        
        if success:
            # List models
            models = await client.list_models()
            print(f"🤖 Found {len(models)} models:")
            
            for model in models:
                print(f"  • {model.name} ({model.size})")
                print(f"    Provider: {model.provider.value}")
                print(f"    Description: {model.description}")
        
        # Check health
        healthy = await client.health_check()
        print(f"💚 Health check: {'✅ Healthy' if healthy else '❌ Unhealthy'}")
        
        # Cleanup
        await client.close()
        print("🧹 Cleanup complete")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ollama_fix())
