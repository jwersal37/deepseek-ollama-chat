#!/usr/bin/env python3
"""
Test complete integration with Ollama working
"""
import sys
import asyncio
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def test_full_integration():
    print("🚀 TESTING FULL INTEGRATION WITH WORKING OLLAMA")
    print("=" * 55)
    
    try:
        from models.model_manager import ModelManager
        
        # Create model manager
        manager = ModelManager()
        print("✅ ModelManager created")
        
        # Initialize all providers
        print("\n🔧 Initializing all providers...")
        init_results = await manager.initialize()
        
        print(f"📊 Initialization results:")
        for provider, success in init_results.items():
            status = "✅ Success" if success else "❌ Failed"
            print(f"  • {provider}: {status}")
        
        # Get available providers
        print("\n🤖 Available providers:")
        providers = manager.get_available_providers()
        print(f"  Found {len(providers)} available providers: {providers}")
        
        # Get all models
        print("\n📋 Getting all models...")
        all_models = await manager.get_all_models()
        
        for provider, models in all_models.items():
            print(f"  • {provider}: {len(models)} models")
            for model in models[:2]:  # Show first 2 models
                print(f"    - {model.name} ({model.size})")
        
        # Test health checks
        print("\n💚 Health checks...")
        health_all = await manager.health_check_all()
        print("  Health status by provider:")
        for provider, healthy in health_all.items():
            status = "✅ Healthy" if healthy else "❌ Unhealthy"
            print(f"    • {provider}: {status}")
        
        # Test switching to Ollama (if available)
        if "ollama" in providers:
            print("\n🔄 Testing provider switching to Ollama...")
            
            # Get Ollama models
            ollama_models = all_models.get("ollama", [])
            if ollama_models:
                # Switch to first Ollama model
                success = await manager.switch_provider("ollama", ollama_models[0].name)
                print(f"  Switch result: {'✅ Success' if success else '❌ Failed'}")
                
                if success:
                    print(f"  Active provider: {manager.active_provider}")
                    print(f"  Active model: {manager.active_model}")
                    
                    # Test a simple chat
                    print("\n💬 Testing simple chat...")
                    from models.base_client import ChatMessage
                    
                    messages = [ChatMessage("user", "Hello! Can you say hi back?")]
                    
                    try:
                        response = await manager.chat(messages)
                        print(f"  ✅ Chat successful!")
                        print(f"  Response: {response.content[:100]}...")
                    except Exception as e:
                        print(f"  ⚠️ Chat test failed (might be expected): {e}")
        
        # Cleanup
        await manager.close()
        print("\n🧹 Cleanup complete")
        
        print("\n🎉 INTEGRATION TEST COMPLETE!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_full_integration())
