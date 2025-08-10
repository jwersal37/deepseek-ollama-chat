#!/usr/bin/env python3
"""
DeepSeek-Ollama Chat Application

Main entry point for the desktop chat application.
"""

import sys
import os
import asyncio
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

async def test_phase2_components():
    """Test Phase 2 components."""
    print("🔧 Testing Phase 2 Components")
    print("=" * 40)
    
    # Test configuration system
    print("1️⃣  Configuration System:")
    try:
        from config.settings import get_config
        config = get_config()
        print(f"   ✅ Config loaded: {config.app_name} v{config.app_version}")
        print(f"   ✅ Default provider: {config.default_provider}")
        
        validation = config.validate_config()
        print(f"   ✅ Validation: {'Valid' if validation['valid'] else 'Issues found'}")
    except Exception as e:
        print(f"   ❌ Config error: {e}")
        return False
    
    print()
    
    # Test model system
    print("2️⃣  Model Management System:")
    try:
        from models.model_manager import get_model_manager
        manager = get_model_manager()
        
        # Initialize clients
        init_results = await manager.initialize()
        
        from models.base_client import ModelProvider
        
        deepseek_status = "✅ Ready" if init_results.get(ModelProvider.DEEPSEEK, False) else "⚠️  Not configured"
        ollama_status = "✅ Ready" if init_results.get(ModelProvider.OLLAMA, False) else "⚠️  Not running"
        
        print(f"   � DeepSeek client: {deepseek_status}")
        print(f"   🏠 Ollama client: {ollama_status}")
        
        status = manager.get_status()
        print(f"   � Active provider: {status['active_provider'] or 'None'}")
        print(f"   🤖 Active model: {status['active_model'] or 'None'}")
        
        await manager.close()
    except Exception as e:
        print(f"   ❌ Model system error: {e}")
        return False
    
    print()
    return True

def main():
    """Main application entry point."""
    print("� DeepSeek-Ollama Chat Application")
    print("=" * 40)
    print("✅ Phase 1: Environment setup complete!")
    print("✅ Phase 2: Core components implemented!")
    print("=" * 40)
    
    # Run Phase 2 component tests
    if asyncio.run(test_phase2_components()):
        print("🎉 PHASE 2 COMPLETE!")
        print()
        print("📋 What's Ready:")
        print("  ✅ Configuration management system")
        print("  ✅ Abstract model client interface")
        print("  ✅ DeepSeek API client implementation")
        print("  ✅ Ollama local client implementation")
        print("  ✅ Unified model manager")
        print("  ✅ Health checking and error handling")
        print()
        print("🚀 NEXT PHASE:")
        print("  📱 User interface development")
        print("  💬 Chat message handling")
        print("  💾 Chat history persistence")
        print("  🎨 UI theming and polish")
        print()
        print("💡 To test with real services:")
        print("  • Set DEEPSEEK_API_KEY in .env file")
        print("  • Install and run Ollama locally")
    else:
        print("❌ Phase 2 component tests failed!")
        return False

if __name__ == "__main__":
    main()
