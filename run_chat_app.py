#!/usr/bin/env python3
"""
DeepSeek-Ollama Chat Application
Main GUI Entry Point
"""

import sys
import logging
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def main():
    """Launch the chat application GUI."""
    # Setup logging
    log_level = logging.DEBUG if "--debug" in sys.argv else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("🚀 Starting DeepSeek-Ollama Chat Application")
        
        # Import and launch GUI
        from ui.main_window import ChatWindow
        
        app = ChatWindow()
        logger.info("✅ GUI initialized successfully")
        
        # Show welcome message
        print("🎉 DeepSeek-Ollama Chat Application")
        print("=" * 40)
        print("✅ GUI launched successfully!")
        print("💬 Start chatting with AI models!")
        print("🔄 Switch between DeepSeek and Ollama")
        print("⚙️ Configure settings as needed")
        print()
        
        app.run()
        
    except ImportError as e:
        logger.error(f"Failed to import UI components: {e}")
        print("❌ Error: Failed to load UI components.")
        print("Please check your installation and make sure you're in the correct directory.")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)
        
    logger.info("👋 Application closed normally")

if __name__ == "__main__":
    main()
