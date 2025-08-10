#!/usr/bin/env python3
"""
Enhanced DeepSeek-Ollama Chat Application Launcher

This launcher starts the chat application with enhanced logging capabilities.
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    """Launch the chat application with enhanced logging."""
    try:
        # Import and run the main chat window
        from ui.main_window import ChatWindow
        
        print("🚀 Starting DeepSeek-Ollama Chat with Enhanced Logging...")
        print("📊 Logging is enabled - check the logs directory for detailed information")
        print("=" * 60)
        
        # Create and run the chat application
        app = ChatWindow()
        app.run()
        
    except KeyboardInterrupt:
        print("\n👋 Application terminated by user")
    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
