"""
Theme Manager for DeepSeek-Ollama Chat.

This module provides centralized theme management, including theme switching,
preference saving, and application of themes to UI components.
"""

import tkinter as tk
import logging
from typing import Dict, Optional, Any, Callable, List
from pathlib import Path
import json

from .base_theme import BaseTheme
from .light_theme import LightTheme
from .dark_theme import DarkTheme


class ThemeManager:
    """Manages themes for the application."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize the theme manager.
        
        Args:
            config_path: Path to configuration file for saving preferences
        """
        self.config_path = config_path
        self.current_theme: Optional[BaseTheme] = None
        self.available_themes: Dict[str, BaseTheme] = {}
        self.theme_change_callbacks: List[Callable[[BaseTheme], None]] = []
        
        # Initialize available themes
        self._initialize_themes()
        
        # Load saved preference or default to light
        self._load_theme_preference()
        
        logging.info(f"ThemeManager initialized with {len(self.available_themes)} themes")
    
    def _initialize_themes(self):
        """Initialize all available themes."""
        # Register built-in themes
        light_theme = LightTheme()
        dark_theme = DarkTheme()
        
        self.available_themes[light_theme.name] = light_theme
        self.available_themes[dark_theme.name] = dark_theme
        
        logging.debug(f"Initialized themes: {list(self.available_themes.keys())}")
    
    def _load_theme_preference(self):
        """Load saved theme preference from config file."""
        if self.config_path and self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    preferred_theme = config.get('theme', 'Light')
                    
                if preferred_theme in self.available_themes:
                    self.current_theme = self.available_themes[preferred_theme]
                    logging.info(f"Loaded saved theme preference: {preferred_theme}")
                else:
                    logging.warning(f"Saved theme '{preferred_theme}' not found, using Light")
                    self.current_theme = self.available_themes['Light']
            except (json.JSONDecodeError, KeyError, IOError) as e:
                logging.warning(f"Could not load theme preference: {e}, using Light theme")
                self.current_theme = self.available_themes['Light']
        else:
            # Default to light theme
            self.current_theme = self.available_themes['Light']
            logging.info("No saved preference found, using Light theme")
    
    def _save_theme_preference(self):
        """Save current theme preference to config file."""
        if not self.config_path or not self.current_theme:
            return
            
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing config or create new
            config = {}
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
            
            # Update theme preference
            config['theme'] = self.current_theme.name
            
            # Save config
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
                
            logging.info(f"Saved theme preference: {self.current_theme.name}")
        except Exception as e:
            logging.error(f"Could not save theme preference: {e}")
    
    def get_available_themes(self) -> List[str]:
        """Get list of available theme names.
        
        Returns:
            List of theme names
        """
        return list(self.available_themes.keys())
    
    def get_current_theme(self) -> Optional[BaseTheme]:
        """Get the currently active theme.
        
        Returns:
            Current theme instance or None if not set
        """
        return self.current_theme
    
    def set_theme(self, theme_name: str) -> bool:
        """Set the active theme.
        
        Args:
            theme_name: Name of the theme to activate
            
        Returns:
            True if theme was set successfully, False otherwise
        """
        if theme_name not in self.available_themes:
            logging.error(f"Theme '{theme_name}' not found")
            return False
        
        old_theme = self.current_theme.name if self.current_theme else None
        self.current_theme = self.available_themes[theme_name]
        
        # Save preference
        self._save_theme_preference()
        
        # Notify callbacks
        self._notify_theme_change()
        
        logging.info(f"Theme changed from '{old_theme}' to '{theme_name}'")
        return True
    
    def register_theme_change_callback(self, callback: Callable[[BaseTheme], None]):
        """Register a callback for theme changes.
        
        Args:
            callback: Function to call when theme changes, receives new theme
        """
        self.theme_change_callbacks.append(callback)
        logging.debug(f"Registered theme change callback: {callback.__name__}")
    
    def _notify_theme_change(self):
        """Notify all registered callbacks of theme change."""
        if not self.current_theme:
            return
            
        for callback in self.theme_change_callbacks:
            try:
                callback(self.current_theme)
            except Exception as e:
                logging.error(f"Theme change callback failed: {e}")
    
    def apply_theme_to_widget(self, widget, widget_type: str):
        """Apply current theme to a widget.
        
        Args:
            widget: The tkinter widget to style
            widget_type: Type of widget ('button', 'entry', 'text', etc.)
        """
        if self.current_theme:
            self.current_theme.apply_to_widget(widget, widget_type)
    
    def get_theme_config(self, widget_type: str) -> Dict[str, Any]:
        """Get theme configuration for a widget type.
        
        Args:
            widget_type: Type of widget
            
        Returns:
            Configuration dictionary
        """
        if self.current_theme:
            return self.current_theme.get_tkinter_config(widget_type)
        return {}
    
    def apply_theme_to_window(self, window: tk.Tk):
        """Apply current theme to a window and all its children.
        
        Args:
            window: The tkinter window to theme
        """
        if not self.current_theme:
            return
            
        # Apply to main window
        window.configure(**self.get_theme_config('window'))
        
        # Recursively apply to all children
        self._apply_theme_recursive(window)
        
        logging.debug(f"Applied {self.current_theme.name} theme to window")
    
    def _apply_theme_recursive(self, widget):
        """Recursively apply theme to widget and its children.
        
        Args:
            widget: Widget to apply theme to
        """
        # Map widget classes to our theme types
        widget_type_map = {
            'Tk': 'window',
            'Toplevel': 'window',
            'Frame': 'frame',
            'Button': 'button',
            'Entry': 'entry',
            'Text': 'text',
            'Label': 'label',
            'Listbox': 'listbox',
            'Scrollbar': 'scrollbar'
        }
        
        widget_class = widget.winfo_class()
        theme_type = widget_type_map.get(widget_class, 'frame')
        
        try:
            config = self.get_theme_config(theme_type)
            if config:
                widget.configure(**config)
        except tk.TclError as e:
            # Some widgets might not support all configuration options
            logging.debug(f"Could not apply theme to {widget_class}: {e}")
        
        # Apply to children
        for child in widget.winfo_children():
            self._apply_theme_recursive(child)
    
    def get_chat_message_style(self, is_user: bool) -> Dict[str, Any]:
        """Get styling for chat messages.
        
        Args:
            is_user: True for user messages, False for assistant messages
            
        Returns:
            Style configuration dictionary
        """
        if self.current_theme and hasattr(self.current_theme, 'get_chat_message_style'):
            return self.current_theme.get_chat_message_style(is_user)
        elif self.current_theme:
            # Fallback to generic text styling
            return self.get_theme_config('text')
        else:
            # No theme available, return empty dict
            return {}


# Global theme manager instance
_theme_manager: Optional[ThemeManager] = None


def get_theme_manager(config_path: Optional[Path] = None) -> ThemeManager:
    """Get the global theme manager instance.
    
    Args:
        config_path: Path to config file (only used on first call)
        
    Returns:
        ThemeManager instance
    """
    global _theme_manager
    if _theme_manager is None:
        _theme_manager = ThemeManager(config_path)
    return _theme_manager


def initialize_theme_system(config_path: Optional[Path] = None):
    """Initialize the theme system.
    
    Args:
        config_path: Path to configuration file
    """
    global _theme_manager
    _theme_manager = ThemeManager(config_path)
    logging.info("Theme system initialized")
