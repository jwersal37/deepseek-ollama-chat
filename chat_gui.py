#!/usr/bin/env python3
"""
GUI Launcher for DeepSeek-Ollama Chat Application
"""

import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

def main():
    """Main entry point for the GUI application."""
    # Setup logging
    log_level = logging.DEBUG if "--debug" in sys.argv else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting DeepSeek-Ollama Chat GUI")
    
    try:
        # Import and run the GUI
        from ui.main_window import ChatWindow
        
        app = ChatWindow()
        logger.info("GUI initialized successfully")
        
        app.run()
        
    except ImportError as e:
        logger.error(f"Failed to import UI components: {e}")
        print("Error: Failed to load UI components. Please check your installation.")
        print("Make sure you're running from the correct directory.")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"Error: {e}")
        sys.exit(1)
        
    logger.info("Application shutdown complete")

if __name__ == "__main__":
    main()
