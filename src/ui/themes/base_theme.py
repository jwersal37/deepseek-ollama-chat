"""
Base theme class defining the structure for all themes in DeepSeek-Ollama Chat.

This module provides the base theme class that all specific themes inherit from,
ensuring consistent structure and providing default values.
"""

import tkinter as tk
import logging
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class ThemeColors:
    """Color definitions for a theme."""
    
    # Background colors
    primary_bg: str = "#ffffff"
    secondary_bg: str = "#f5f5f5"
    tertiary_bg: str = "#e9ecef"
    
    # Text colors
    primary_text: str = "#212529"
    secondary_text: str = "#6c757d"
    accent_text: str = "#0d6efd"
    
    # Button colors
    button_bg: str = "#0d6efd"
    button_fg: str = "#ffffff"
    button_hover: str = "#0b5ed7"
    button_active: str = "#0a58ca"
    
    # Input/Entry colors
    entry_bg: str = "#ffffff"
    entry_fg: str = "#212529"
    entry_border: str = "#ced4da"
    entry_focus: str = "#86b7fe"
    
    # Chat area colors
    user_message_bg: str = "#e3f2fd"
    assistant_message_bg: str = "#f8f9fa"
    message_border: str = "#dee2e6"
    
    # Status and accent colors
    success: str = "#198754"
    warning: str = "#ffc107"
    error: str = "#dc3545"
    info: str = "#0dcaf0"
    
    # Scrollbar colors
    scrollbar_bg: str = "#f8f9fa"
    scrollbar_thumb: str = "#6c757d"
    scrollbar_hover: str = "#495057"


@dataclass 
class ThemeFonts:
    """Font definitions for a theme."""
    
    # Font families
    default_family: str = "Segoe UI"
    monospace_family: str = "Consolas"
    
    # Font sizes
    default_size: int = 10
    small_size: int = 8
    large_size: int = 12
    title_size: int = 14
    
    # Font weights
    normal_weight: str = "normal"
    bold_weight: str = "bold"


@dataclass
class ThemeSpacing:
    """Spacing and sizing definitions for a theme."""
    
    # Padding values
    small_padding: int = 4
    medium_padding: int = 8
    large_padding: int = 16
    
    # Margins
    small_margin: int = 2
    medium_margin: int = 5
    large_margin: int = 10
    
    # Widget sizes
    button_height: int = 30
    entry_height: int = 25
    scrollbar_width: int = 15
    
    # Window sizing
    min_window_width: int = 800
    min_window_height: int = 600
    default_window_width: int = 1000
    default_window_height: int = 700


class BaseTheme:
    """Base theme class that all themes inherit from."""
    
    def __init__(self, name: str):
        """Initialize the base theme.
        
        Args:
            name: The human-readable name of the theme
        """
        self.name = name
        self.colors = ThemeColors()
        self.fonts = ThemeFonts()
        self.spacing = ThemeSpacing()
    
    def get_style_config(self) -> Dict[str, Any]:
        """Get the complete style configuration for this theme.
        
        Returns:
            Dictionary containing all theme configuration for UI application
        """
        return {
            'colors': self.colors,
            'fonts': self.fonts,
            'spacing': self.spacing,
            'name': self.name
        }
    
    def get_tkinter_config(self, widget_type: str) -> Dict[str, Any]:
        """Get tkinter-specific configuration for a widget type.
        
        Args:
            widget_type: Type of widget ('window', 'button', 'entry', 'text', etc.)
            
        Returns:
            Dictionary of tkinter configuration options
        """
        configs = {
            'window': {
                'bg': self.colors.primary_bg
            },
            'frame': {
                'bg': self.colors.primary_bg,
                'relief': 'flat'
            },
            'button': {
                'bg': self.colors.button_bg,
                'fg': self.colors.button_fg,
                'activebackground': self.colors.button_hover,
                'relief': 'flat',
                'font': (self.fonts.default_family, self.fonts.default_size),
                'height': 1,
                'pady': self.spacing.small_padding
            },
            'entry': {
                'bg': self.colors.entry_bg,
                'fg': self.colors.entry_fg,
                'insertbackground': self.colors.primary_text,
                'selectbackground': self.colors.entry_focus,
                'relief': 'solid',
                'bd': 1,
                'font': (self.fonts.default_family, self.fonts.default_size)
            },
            'text': {
                'bg': self.colors.primary_bg,
                'fg': self.colors.primary_text,
                'insertbackground': self.colors.primary_text,
                'selectbackground': self.colors.entry_focus,
                'relief': 'flat',
                'font': (self.fonts.default_family, self.fonts.default_size),
                'wrap': 'word'
            },
            'scrolledtext': {
                'bg': self.colors.primary_bg,
                'fg': self.colors.primary_text,
                'insertbackground': self.colors.primary_text,
                'selectbackground': self.colors.entry_focus,
                'relief': 'flat',
                'font': (self.fonts.default_family, self.fonts.default_size),
                'wrap': 'word'
            },
            'label': {
                'bg': self.colors.primary_bg,
                'fg': self.colors.primary_text,
                'font': (self.fonts.default_family, self.fonts.default_size)
            },
            'listbox': {
                'bg': self.colors.secondary_bg,
                'fg': self.colors.primary_text,
                'selectbackground': self.colors.entry_focus,
                'relief': 'flat',
                'font': (self.fonts.default_family, self.fonts.default_size)
            }
        }
        
        return configs.get(widget_type, {})
    
    def apply_to_widget(self, widget, widget_type: str):
        """Apply theme styling to a specific widget.
        
        Args:
            widget: The tkinter widget to style
            widget_type: Type of widget to determine appropriate styling
        """
        config = self.get_tkinter_config(widget_type)
        if config:
            try:
                widget.configure(**config)
            except tk.TclError as e:
                # Some configuration options might not be available for all widgets
                logging.warning(f"Could not apply theme config to {widget_type}: {e}")
