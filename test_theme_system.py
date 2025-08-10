"""
Test script for the theme system.

This script tests the basic functionality of our theme system
before integrating it into the main application.
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

from ui.themes import ThemeManager, get_theme_manager

def test_theme_system():
    """Test basic theme system functionality."""
    print("🎨 Testing Theme System...")
    
    # Test theme manager initialization
    theme_manager = get_theme_manager()
    print(f"✅ Theme manager initialized")
    
    # Test available themes
    themes = theme_manager.get_available_themes()
    print(f"✅ Available themes: {themes}")
    
    # Test current theme
    current = theme_manager.get_current_theme()
    print(f"✅ Current theme: {current.name if current else 'None'}")
    
    # Test theme switching
    print("🔄 Testing theme switching...")
    for theme_name in themes:
        success = theme_manager.set_theme(theme_name)
        print(f"  {theme_name}: {'✅' if success else '❌'}")
    
    # Test theme configuration
    print("🎛️ Testing theme configuration...")
    button_config = theme_manager.get_theme_config('button')
    print(f"  Button config keys: {list(button_config.keys())}")
    
    # Test chat message styling
    user_style = theme_manager.get_chat_message_style(True)
    assistant_style = theme_manager.get_chat_message_style(False)
    print(f"  User message style keys: {list(user_style.keys())}")
    print(f"  Assistant message style keys: {list(assistant_style.keys())}")
    
    print("🎉 Theme system test completed!")
    return True

if __name__ == "__main__":
    try:
        test_theme_system()
    except Exception as e:
        print(f"❌ Theme system test failed: {e}")
        import traceback
        traceback.print_exc()
