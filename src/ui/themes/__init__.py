"""
Theme system for DeepSeek-Ollama Chat

This module provides a comprehensive theming system for the application,
supporting multiple visual themes (light, dark, etc.) with easy switching.
"""

from .theme_manager import ThemeManager, get_theme_manager, initialize_theme_system
from .base_theme import BaseTheme
from .light_theme import LightTheme
from .dark_theme import DarkTheme

__all__ = ['ThemeManager', 'get_theme_manager', 'initialize_theme_system', 'BaseTheme', 'LightTheme', 'DarkTheme']
