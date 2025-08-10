#!/usr/bin/env python3
"""
DeepSeek-Ollama Chat Application Launcher
Cross-platform launcher for the chat GUI
"""

import sys
import os
import subprocess
from pathlib import Path

def main():
    """Launch the chat application."""
    print("🚀 DeepSeek-Ollama Chat Launcher")
    print("=" * 40)
    
    # Get project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Check virtual environment
    if sys.platform == "win32":
        python_exe = project_dir / "venv" / "Scripts" / "python.exe"
    else:
        python_exe = project_dir / "venv" / "bin" / "python"
    
    if not python_exe.exists():
        print("❌ Virtual environment not found!")
        print("Please run setup first or check your installation.")
        input("Press Enter to exit...")
        return 1
    
    # Check if GUI test exists
    gui_script = project_dir / "test_gui.py"
    if not gui_script.exists():
        print("❌ GUI script not found!")
        print("Please check your installation.")
        input("Press Enter to exit...")
        return 1
    
    print("🔧 Starting virtual environment...")
    print("🎨 Launching GUI...")
    print()
    
    try:
        # Launch the GUI
        result = subprocess.run([str(python_exe), str(gui_script)], cwd=project_dir)
        
        print()
        if result.returncode == 0:
            print("✅ Application closed normally.")
        else:
            print(f"⚠️ Application exited with code: {result.returncode}")
            
    except KeyboardInterrupt:
        print("\n⚠️ Application interrupted by user.")
        return 1
    except Exception as e:
        print(f"❌ Failed to launch application: {e}")
        input("Press Enter to exit...")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    
    # Pause on Windows for debugging
    if sys.platform == "win32" and exit_code != 0:
        input("Press Enter to exit...")
    
    sys.exit(exit_code)
