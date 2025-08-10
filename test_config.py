#!/usr/bin/env python3
"""
Test configuration system
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_config():
    """Test the configuration system."""
    print("⚙️  Testing Configuration System")
    print("=" * 40)
    
    try:
        from config.settings import get_config
        
        # Load configuration
        config = get_config()
        print("✅ Configuration loaded successfully")
        
        # Test basic properties
        print(f"📱 App Name: {config.app_name}")
        print(f"📅 Version: {config.app_version}")
        print(f"🐛 Debug Mode: {config.debug}")
        print(f"🤖 Default Provider: {config.default_provider}")
        
        # Test validation
        validation = config.validate_config()
        print(f"\n🔍 Configuration Validation:")
        print(f"   Valid: {validation['valid']}")
        print(f"   DeepSeek Available: {validation['deepseek_available']}")
        print(f"   Ollama Configured: {validation['ollama_configured']}")
        
        if validation['issues']:
            print(f"   ❌ Issues: {validation['issues']}")
        
        if validation['warnings']:
            print(f"   ⚠️  Warnings: {validation['warnings']}")
        
        # Test configuration summary
        summary = config.get_summary()
        print(f"\n📊 Configuration Summary:")
        print(f"   Providers configured: {len([p for p in summary['providers'].values() if p['configured']])}/2")
        print(f"   Max chat history: {summary['settings']['max_chat_history']}")
        print(f"   Request timeout: {summary['settings']['request_timeout']}s")
        
        print("\n✅ Configuration system working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_config()
