#!/usr/bin/env python3
"""
Test DeepSeek API key configuration
"""
import sys
import asyncio
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def test_deepseek_integration():
    print("🔑 TESTING DEEPSEEK API KEY INTEGRATION")
    print("=" * 50)
    
    try:
        # Test configuration loading
        print("1️⃣ Testing configuration loading...")
        from config.settings import get_config
        
        config = get_config()
        print(f"   API Key loaded: {'✅ Yes' if config.deepseek_api_key else '❌ No'}")
        print(f"   API Key (masked): {config.deepseek_api_key[:10]}...{config.deepseek_api_key[-4:] if config.deepseek_api_key else 'None'}")
        
        # Test configuration validation
        print("\n2️⃣ Testing configuration validation...")
        validation = config.validate_config()
        print(f"   Config valid: {'✅ Yes' if validation['valid'] else '❌ No'}")
        print(f"   DeepSeek available: {'✅ Yes' if validation['deepseek_available'] else '❌ No'}")
        print(f"   Ollama available: {'✅ Yes' if validation['ollama_configured'] else '❌ No'}")
        
        if validation['warnings']:
            print("   Warnings:")
            for warning in validation['warnings']:
                print(f"     ⚠️ {warning}")
                
        if validation['issues']:
            print("   Issues:")
            for issue in validation['issues']:
                print(f"     ❌ {issue}")
        
        # Test DeepSeek client
        print("\n3️⃣ Testing DeepSeek client initialization...")
        from models.deepseek_client import DeepSeekClient
        
        deepseek_client = DeepSeekClient()
        init_success = await deepseek_client.initialize()
        print(f"   Initialization: {'✅ Success' if init_success else '❌ Failed'}")
        
        if init_success:
            # Test health check
            print("\n4️⃣ Testing DeepSeek health check...")
            health = await deepseek_client.health_check()
            print(f"   Health check: {'✅ Healthy' if health else '❌ Unhealthy'}")
            
            # Test model listing
            print("\n5️⃣ Testing DeepSeek model listing...")
            models = await deepseek_client.list_models()
            print(f"   Available models: {len(models)}")
            for model in models:
                print(f"     • {model.name}: {model.description}")
        
        # Test Model Manager with both providers
        print("\n6️⃣ Testing Model Manager with both providers...")
        from models.model_manager import ModelManager
        
        manager = ModelManager()
        init_results = await manager.initialize()
        
        print("   Initialization results:")
        for provider, success in init_results.items():
            status = "✅ Success" if success else "❌ Failed"
            print(f"     • {provider}: {status}")
        
        providers = manager.get_available_providers()
        print(f"   Available providers: {len(providers)} - {[p.value for p in providers]}")
        
        # Health check all
        health_all = await manager.health_check_all()
        print("   Provider health:")
        for provider, healthy in health_all.items():
            status = "✅ Healthy" if healthy else "❌ Unhealthy"
            print(f"     • {provider}: {status}")
        
        # Test simple chat with DeepSeek (if available)
        if "deepseek" in [p.value for p in providers]:
            print("\n7️⃣ Testing simple DeepSeek chat...")
            
            # Switch to DeepSeek
            switch_success = await manager.switch_provider("deepseek")
            if switch_success:
                print(f"   Switched to DeepSeek: ✅ Success")
                print(f"   Active model: {manager.active_model}")
                
                # Simple chat test
                from models.base_client import ChatMessage
                messages = [ChatMessage("user", "Hello! Please respond with just 'Hi there!' to test the connection.")]
                
                try:
                    response = await manager.chat(messages)
                    print(f"   ✅ Chat successful!")
                    print(f"   Response: {response.content}")
                except Exception as e:
                    print(f"   ⚠️ Chat failed: {e}")
        
        # Cleanup
        await manager.close()
        print("\n🧹 Cleanup complete")
        
        print("\n🎉 DEEPSEEK INTEGRATION TEST COMPLETE!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_deepseek_integration())
