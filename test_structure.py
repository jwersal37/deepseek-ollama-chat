#!/usr/bin/env python3
"""
Test module structure and imports
"""

import sys
import os
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_module_imports():
    """Test that all our modules can be imported."""
    print("📦 Testing module structure...")
    
    modules_to_test = [
        ('config', 'Configuration management'),
        ('models', 'AI model clients'),
        ('ui', 'User interface components'),
        ('utils', 'Utility functions'),
        ('data', 'Data persistence'),
    ]
    
    success_count = 0
    
    for module_name, description in modules_to_test:
        try:
            module = __import__(module_name)
            print(f"   ✅ {module_name:10} - {description}")
            success_count += 1
        except ImportError as e:
            print(f"   ❌ {module_name:10} - FAILED: {e}")
    
    print(f"\n📊 Module Import Result: {success_count}/{len(modules_to_test)} modules imported")
    return success_count == len(modules_to_test)

def test_file_structure():
    """Test that all expected files exist."""
    print("\n📁 Testing file structure...")
    
    expected_files = [
        "src/main.py",
        "src/__init__.py",
        "src/config/__init__.py",
        "src/models/__init__.py",
        "src/ui/__init__.py",
        "src/utils/__init__.py",
        "src/data/__init__.py",
        "requirements.txt",
        ".env.example",
        "README.md",
    ]
    
    success_count = 0
    
    for file_path in expected_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
            success_count += 1
        else:
            print(f"   ❌ {file_path} - MISSING")
    
    print(f"\n📊 File Structure Result: {success_count}/{len(expected_files)} files found")
    return success_count == len(expected_files)

def main():
    """Run structure tests."""
    print("🏗️  PHASE 1 STRUCTURE TESTING")
    print("=" * 40)
    
    module_test = test_module_imports()
    file_test = test_file_structure()
    
    print("\n" + "=" * 40)
    
    if module_test and file_test:
        print("🎉 ALL STRUCTURE TESTS PASSED!")
        print("✅ Project structure is ready for development")
    else:
        print("⚠️  Some structure tests failed")
    
    return module_test and file_test

if __name__ == "__main__":
    main()
