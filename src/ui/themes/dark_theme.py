"""
Dark theme implementation for DeepSeek-Ollama Chat.

This theme provides a modern dark appearance that's easy on the eyes,
especially for extended coding/chat sessions.
"""

from .base_theme import BaseTheme, ThemeColors, ThemeFonts, ThemeSpacing


class DarkTheme(BaseTheme):
    """Dark theme with modern, eye-friendly appearance."""
    
    def __init__(self):
        """Initialize the dark theme."""
        super().__init__("Dark")
        
        # Customize colors for dark theme
        self.colors = ThemeColors(
            # Background colors - dark grays and blacks
            primary_bg="#1e1e1e",
            secondary_bg="#252526",
            tertiary_bg="#2d2d30",
            
            # Text colors - light text on dark backgrounds
            primary_text="#cccccc",
            secondary_text="#969696",
            accent_text="#569cd6",  # VS Code-style blue
            
            # Button colors - darker blue with good contrast
            button_bg="#0e639c",
            button_fg="#ffffff",
            button_hover="#1177bb",
            button_active="#094771",
            
            # Input/Entry colors - dark with light text
            entry_bg="#3c3c3c",
            entry_fg="#cccccc",
            entry_border="#463f42",
            entry_focus="#007acc",
            
            # Chat area colors - subtle variations for readability
            user_message_bg="#2d3748",
            assistant_message_bg="#1a202c",
            message_border="#4a5568",
            
            # Status colors - bright enough to stand out on dark background
            success="#48bb78",
            warning="#ed8936",
            error="#f56565",
            info="#4fd1c7",
            
            # Scrollbar colors - dark theme appropriate
            scrollbar_bg="#2d2d30",
            scrollbar_thumb="#424242",
            scrollbar_hover="#6e6e6e"
        )
        
        # Font configuration - same as light but optimized for dark
        self.fonts = ThemeFonts(
            default_family="Segoe UI",
            monospace_family="Consolas",
            default_size=10,
            small_size=8,
            large_size=12,
            title_size=14,
            normal_weight="normal",
            bold_weight="bold"
        )
        
        # Spacing - identical to light theme for consistency
        self.spacing = ThemeSpacing(
            small_padding=4,
            medium_padding=8,
            large_padding=16,
            small_margin=2,
            medium_margin=5,
            large_margin=10,
            button_height=30,
            entry_height=25,
            scrollbar_width=15,
            min_window_width=800,
            min_window_height=600,
            default_window_width=1000,
            default_window_height=700
        )
    
    def get_chat_message_style(self, is_user: bool) -> dict:
        """Get styling for chat messages.
        
        Args:
            is_user: True for user messages, False for assistant messages
            
        Returns:
            Dictionary of styling options
        """
        if is_user:
            return {
                'bg': self.colors.user_message_bg,
                'fg': self.colors.primary_text,
                'relief': 'flat',
                'bd': 1,
                'font': (self.fonts.default_family, self.fonts.default_size),
                'selectbackground': self.colors.entry_focus
            }
        else:
            return {
                'bg': self.colors.assistant_message_bg,
                'fg': self.colors.primary_text,
                'relief': 'flat',
                'bd': 1,
                'font': (self.fonts.default_family, self.fonts.default_size),
                'selectbackground': self.colors.entry_focus
            }
