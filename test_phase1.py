#!/usr/bin/env python3
"""
Detailed package testing for Phase 1
"""

def test_requests():
    """Test requests library functionality."""
    import requests
    print("🌐 Testing requests library...")
    try:
        # Test basic functionality (no actual request)
        session = requests.Session()
        print("   ✅ requests.Session() created successfully")
        print("   ✅ Ready for HTTP API calls")
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_ollama():
    """Test Ollama client library."""
    import ollama
    print("🤖 Testing Ollama library...")
    try:
        # Test client creation (won't connect without server)
        client = ollama.Client()
        print("   ✅ ollama.Client() created successfully")
        print("   ✅ Ready for local model connections")
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_dotenv():
    """Test environment variable loading."""
    from dotenv import load_dotenv
    import os
    print("⚙️  Testing python-dotenv...")
    try:
        # Test loading env file
        load_dotenv('.env.example')
        print("   ✅ dotenv.load_dotenv() works")
        print("   ✅ Ready for configuration loading")
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_tkinter():
    """Test tkinter GUI framework."""
    print("🖼️  Testing tkinter GUI...")
    try:
        import tkinter as tk
        # Test creating a root window (don't show it)
        root = tk.Tk()
        root.withdraw()  # Hide the window
        print("   ✅ tkinter.Tk() created successfully")
        print("   ✅ Ready for GUI development")
        root.destroy()
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_async():
    """Test async functionality."""
    print("⚡ Testing async capabilities...")
    try:
        import asyncio
        import aiohttp
        print("   ✅ asyncio available")
        print("   ✅ aiohttp available")
        print("   ✅ Ready for async operations")
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_utilities():
    """Test utility libraries."""
    print("🛠️  Testing utility libraries...")
    try:
        import json
        import pathlib
        import markdown
        import colorama
        print("   ✅ JSON processing ready")
        print("   ✅ Path utilities ready")
        print("   ✅ Markdown rendering ready")
        print("   ✅ Colored output ready")
        return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    """Run all Phase 1 tests."""
    print("🧪 PHASE 1 COMPREHENSIVE TESTING")
    print("=" * 50)
    
    tests = [
        test_requests,
        test_ollama,
        test_dotenv,
        test_tkinter,
        test_async,
        test_utilities
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"   ❌ Test failed with exception: {e}")
            print()
    
    print("=" * 50)
    print(f"📊 FINAL RESULT: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL PHASE 1 TESTS PASSED!")
        print("✅ Ready to proceed to Phase 2")
    else:
        print("⚠️  Some tests failed. Please check the setup.")
    
    return passed == total

if __name__ == "__main__":
    main()
