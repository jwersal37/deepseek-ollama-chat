"""
Light theme implementation for DeepSeek-Ollama Chat.

This theme provides a clean, light appearance similar to the current
application design, serving as the default theme.
"""

from .base_theme import BaseTheme, ThemeColors, ThemeFonts, ThemeSpacing


class LightTheme(BaseTheme):
    """Light theme with clean, bright appearance."""
    
    def __init__(self):
        """Initialize the light theme."""
        super().__init__("Light")
        
        # Customize colors for light theme
        self.colors = ThemeColors(
            # Background colors - clean whites and light grays
            primary_bg="#ffffff",
            secondary_bg="#f8f9fa",
            tertiary_bg="#e9ecef",
            
            # Text colors - dark text on light backgrounds
            primary_text="#212529",
            secondary_text="#6c757d",
            accent_text="#0d6efd",
            
            # Button colors - blue accent
            button_bg="#0d6efd",
            button_fg="#ffffff",
            button_hover="#0b5ed7",
            button_active="#0a58ca",
            
            # Input/Entry colors
            entry_bg="#ffffff",
            entry_fg="#212529",
            entry_border="#ced4da",
            entry_focus="#86b7fe",
            
            # Chat area colors - subtle blue for user messages
            user_message_bg="#e3f2fd",
            assistant_message_bg="#f8f9fa",
            message_border="#dee2e6",
            
            # Status colors - standard bootstrap-style colors
            success="#198754",
            warning="#ffc107",
            error="#dc3545",
            info="#0dcaf0",
            
            # Scrollbar colors
            scrollbar_bg="#f8f9fa",
            scrollbar_thumb="#6c757d",
            scrollbar_hover="#495057"
        )
        
        # Font configuration - clean and readable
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
        
        # Spacing - comfortable and clean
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
                'font': (self.fonts.default_family, self.fonts.default_size)
            }
        else:
            return {
                'bg': self.colors.assistant_message_bg,
                'fg': self.colors.primary_text,
                'relief': 'flat',
                'bd': 1,
                'font': (self.fonts.default_family, self.fonts.default_size)
            }
