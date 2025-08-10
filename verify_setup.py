#!/usr/bin/env python3
"""
Dependency verification script for DeepSeek-Ollama Chat
"""

def verify_dependencies():
    """Verify all required dependencies are available."""
    dependencies = {
        'requests': 'HTTP requests library',
        'ollama': 'Ollama Python client',
        'dotenv': 'Environment variable loader (python-dotenv)',
        'asyncio': 'Async I/O support (built-in)',
        'tkinter': 'GUI framework (built-in)',
        'json': 'JSON handling (built-in)',
        'pathlib': 'Path utilities (built-in)',
        'datetime': 'Date/time utilities (built-in)',
    }
    
    print("🔍 Verifying dependencies...")
    print("=" * 40)
    
    success_count = 0
    total_count = len(dependencies)
    
    for module, description in dependencies.items():
        try:
            if module == 'dotenv':
                import dotenv
            else:
                __import__(module)
            print(f"✅ {module:15} - {description}")
            success_count += 1
        except ImportError as e:
            print(f"❌ {module:15} - FAILED: {e}")
    
    print("=" * 40)
    print(f"📊 Result: {success_count}/{total_count} dependencies available")
    
    if success_count == total_count:
        print("🎉 All dependencies verified successfully!")
        return True
    else:
        print("⚠️  Some dependencies are missing. Check installation.")
        return False

if __name__ == "__main__":
    verify_dependencies()
