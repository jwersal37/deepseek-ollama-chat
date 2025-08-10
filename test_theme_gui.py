"""
Theme System Test - Minimal GUI
"""

import sys
from pathlib import Path
import tkinter as tk

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("🎨 Testing Theme System...")

try:
    from ui.themes import get_theme_manager, initialize_theme_system
    from config.settings import get_config
    print("✅ Successfully imported theme system")
    
    # Initialize configuration
    config = get_config()
    print(f"✅ Config loaded, default theme: {config.default_theme}")
    
    # Initialize theme system
    initialize_theme_system(config.theme_config_path)
    theme_manager = get_theme_manager()
    print(f"✅ Theme manager initialized with themes: {theme_manager.get_available_themes()}")
    
    # Create a simple test window
    root = tk.Tk()
    root.title("Theme System Test")
    root.geometry("400x300")
    
    # Apply theme
    theme_manager.apply_theme_to_window(root)
    print(f"✅ Applied {theme_manager.get_current_theme().name} theme to window")
    
    # Create some test widgets
    frame = tk.Frame(root)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    tk.Label(frame, text="Theme System Test", font=('Arial', 16, 'bold')).pack(pady=10)
    tk.Label(frame, text=f"Current Theme: {theme_manager.get_current_theme().name}").pack(pady=5)
    
    # Theme switch buttons
    button_frame = tk.Frame(frame)
    button_frame.pack(pady=10)
    
    def switch_to_light():
        theme_manager.set_theme("Light")
        theme_manager.apply_theme_to_window(root)
        print("🌞 Switched to Light theme")
    
    def switch_to_dark():
        theme_manager.set_theme("Dark") 
        theme_manager.apply_theme_to_window(root)
        print("🌙 Switched to Dark theme")
    
    light_btn = tk.Button(button_frame, text="Light Theme", command=switch_to_light)
    light_btn.pack(side='left', padx=5)
    
    dark_btn = tk.Button(button_frame, text="Dark Theme", command=switch_to_dark)
    dark_btn.pack(side='left', padx=5)
    
    # Apply theme to buttons
    theme_manager.apply_theme_to_widget(light_btn, 'button')
    theme_manager.apply_theme_to_widget(dark_btn, 'button')
    
    tk.Label(frame, text="Click buttons to test theme switching!").pack(pady=10)
    
    print("🚀 Launching theme test GUI...")
    print("💡 Try switching between Light and Dark themes!")
    
    root.mainloop()
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
