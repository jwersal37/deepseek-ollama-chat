#!/usr/bin/env python3
"""
Simple GUI Test
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("🚀 Testing GUI launch...")
print(f"Python path: {src_path}")

try:
    from ui.main_window import ChatWindow
    print("✅ Successfully imported ChatWindow")
    
    print("🎨 Launching GUI...")
    app = ChatWindow()
    app.run()
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
