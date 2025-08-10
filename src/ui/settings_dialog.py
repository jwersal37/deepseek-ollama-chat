"""
Settings dialog for DeepSeek-Ollama Chat Application
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import get_config, reload_config
from ui.themes import get_theme_manager


class SettingsDialog:
    """Settings configuration dialog."""
    
    def __init__(self, parent):
        """Initialize settings dialog."""
        self.parent = parent
        self.config = get_config()
        self.result = None
        
        # Get theme manager
        self.theme_manager = get_theme_manager()
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("600x500")
        self.dialog.resizable(False, False)
        
        # Center on parent
        self.center_on_parent()
        
        # Make dialog modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Setup UI
        self.create_widgets()
        self.load_current_settings()
        
        # Apply current theme
        self.theme_manager._apply_theme_recursive(self.dialog)
        
        # Handle window close
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
    def center_on_parent(self):
        """Center dialog on parent window."""
        self.dialog.update_idletasks()
        
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
        
    def create_widgets(self):
        """Create dialog widgets."""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Provider settings tab
        self.create_provider_tab(notebook)
        
        # Application settings tab
        self.create_app_tab(notebook)
        
        # Chat settings tab
        self.create_chat_tab(notebook)
        
        # Logging settings tab
        self.create_logging_tab(notebook)
        
        # Button frame
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Cancel",
            command=self.on_cancel
        ).pack(side=tk.RIGHT, padx=(5, 0))
        
        ttk.Button(
            button_frame,
            text="Apply",
            command=self.on_apply
        ).pack(side=tk.RIGHT)
        
        ttk.Button(
            button_frame,
            text="OK",
            command=self.on_ok
        ).pack(side=tk.RIGHT, padx=(0, 5))
        
    def create_provider_tab(self, notebook):
        """Create provider settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Providers")
        
        # DeepSeek section
        deepseek_frame = ttk.LabelFrame(frame, text="DeepSeek Configuration")
        deepseek_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # API Key
        ttk.Label(deepseek_frame, text="API Key:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.deepseek_api_key = tk.StringVar(value=self.config.deepseek_api_key or "")
        api_key_entry = ttk.Entry(deepseek_frame, textvariable=self.deepseek_api_key, width=50, show="*")
        api_key_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(
            deepseek_frame,
            text="Show",
            command=lambda: self.toggle_password(api_key_entry)
        ).grid(row=0, column=2, padx=5, pady=5)
        
        # Base URL
        ttk.Label(deepseek_frame, text="Base URL:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.deepseek_base_url = tk.StringVar(value=self.config.deepseek_base_url)
        ttk.Entry(deepseek_frame, textvariable=self.deepseek_base_url, width=50).grid(row=1, column=1, padx=5, pady=5)
        
        # Ollama section
        ollama_frame = ttk.LabelFrame(frame, text="Ollama Configuration")
        ollama_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Host
        ttk.Label(ollama_frame, text="Host:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.ollama_host = tk.StringVar(value=self.config.ollama_host)
        ttk.Entry(ollama_frame, textvariable=self.ollama_host, width=50).grid(row=0, column=1, padx=5, pady=5)
        
        # Default Model
        ttk.Label(ollama_frame, text="Default Model:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.ollama_default_model = tk.StringVar(value=self.config.ollama_default_model)
        ttk.Entry(ollama_frame, textvariable=self.ollama_default_model, width=50).grid(row=1, column=1, padx=5, pady=5)
        
    def create_app_tab(self, notebook):
        """Create application settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Application")
        
        # General settings
        general_frame = ttk.LabelFrame(frame, text="General Settings")
        general_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Default Provider
        ttk.Label(general_frame, text="Default Provider:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.default_provider = tk.StringVar(value=self.config.default_provider)
        provider_combo = ttk.Combobox(
            general_frame,
            textvariable=self.default_provider,
            values=["ollama", "deepseek"],
            state="readonly"
        )
        provider_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Theme
        ttk.Label(general_frame, text="Theme:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.default_theme = tk.StringVar(value=self.config.default_theme)
        
        # Get available themes from theme manager
        theme_manager = get_theme_manager()
        available_themes = theme_manager.get_available_themes()
        
        theme_combo = ttk.Combobox(
            general_frame,
            textvariable=self.default_theme,
            values=available_themes,
            state="readonly"
        )
        theme_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Bind theme change for live preview
        theme_combo.bind('<<ComboboxSelected>>', self.on_theme_preview)
        
        # Debug Mode
        self.debug_mode = tk.BooleanVar(value=self.config.debug)
        ttk.Checkbutton(
            general_frame,
            text="Debug Mode",
            variable=self.debug_mode
        ).grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        # Performance settings
        perf_frame = ttk.LabelFrame(frame, text="Performance")
        perf_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Request Timeout
        ttk.Label(perf_frame, text="Request Timeout (seconds):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.request_timeout = tk.StringVar(value=str(self.config.request_timeout))
        ttk.Entry(perf_frame, textvariable=self.request_timeout, width=10).grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Max Tokens
        ttk.Label(perf_frame, text="Max Tokens:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.max_tokens = tk.StringVar(value=str(self.config.max_tokens))
        ttk.Entry(perf_frame, textvariable=self.max_tokens, width=10).grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
    def create_chat_tab(self, notebook):
        """Create chat settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Chat")
        
        # Chat settings
        chat_frame = ttk.LabelFrame(frame, text="Chat Behavior")
        chat_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Max Chat History
        ttk.Label(chat_frame, text="Max Chat History:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.max_chat_history = tk.StringVar(value=str(self.config.max_chat_history))
        ttk.Entry(chat_frame, textvariable=self.max_chat_history, width=10).grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Auto Save Interval
        ttk.Label(chat_frame, text="Auto Save Interval (seconds):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.auto_save_interval = tk.StringVar(value=str(self.config.auto_save_interval))
        ttk.Entry(chat_frame, textvariable=self.auto_save_interval, width=10).grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Export/Import settings
        export_frame = ttk.LabelFrame(frame, text="Data Management")
        export_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(
            export_frame,
            text="Export Chat History",
            command=self.export_chat_history
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Button(
            export_frame,
            text="Clear All Data",
            command=self.clear_all_data
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
    def create_logging_tab(self, notebook):
        """Create logging settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Logging")
        
        # Logging Level
        level_frame = ttk.LabelFrame(frame, text="Logging Level")
        level_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(level_frame, text="Log Level:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.log_level = tk.StringVar(value=self.config.log_level)
        level_combo = ttk.Combobox(level_frame, textvariable=self.log_level, state="readonly", width=15)
        level_combo["values"] = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
        level_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        # File Logging
        file_frame = ttk.LabelFrame(frame, text="File Logging")
        file_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.log_to_file_var = tk.BooleanVar(value=self.config.log_to_file)
        ttk.Checkbutton(
            file_frame,
            text="Enable file logging",
            variable=self.log_to_file_var
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(file_frame, text="Log File Path:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.log_file_path = tk.StringVar(value=self.config.log_file_path)
        log_path_frame = ttk.Frame(file_frame)
        log_path_frame.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W+tk.E)
        
        ttk.Entry(log_path_frame, textvariable=self.log_file_path, width=40).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(
            log_path_frame,
            text="Browse",
            command=self.browse_log_file
        ).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Chat History Logging
        chat_log_frame = ttk.LabelFrame(frame, text="Chat History Logging")
        chat_log_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.log_chat_history_var = tk.BooleanVar(value=self.config.log_chat_history)
        ttk.Checkbutton(
            chat_log_frame,
            text="Log chat conversations to separate file",
            variable=self.log_chat_history_var
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        # Log Management
        mgmt_frame = ttk.LabelFrame(frame, text="Log Management")
        mgmt_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(
            mgmt_frame,
            text="Open Log Directory",
            command=self.open_log_directory
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Button(
            mgmt_frame,
            text="Clear Log Files",
            command=self.clear_log_files
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
    def browse_log_file(self):
        """Browse for log file location."""
        filename = filedialog.asksaveasfilename(
            title="Select Log File Location",
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.log_file_path.set(filename)
            
    def open_log_directory(self):
        """Open log directory in file explorer."""
        import os
        import subprocess
        
        log_path = Path(self.log_file_path.get())
        log_dir = log_path.parent if log_path.exists() else Path("logs")
        
        if log_dir.exists():
            if os.name == "nt":  # Windows
                subprocess.run(["explorer", str(log_dir)])
            else:
                messagebox.showinfo("Log Directory", f"Log directory: {log_dir}")
        else:
            messagebox.showwarning("Directory Not Found", f"Log directory does not exist: {log_dir}")
            
    def clear_log_files(self):
        """Clear all log files."""
        if messagebox.askyesno("Clear Logs", "Are you sure you want to clear all log files?"):
            messagebox.showinfo("Clear Logs", "Log files would be cleared (not implemented yet)")
        
    def toggle_password(self, entry):
        """Toggle password visibility."""
        if entry.cget("show") == "*":
            entry.config(show="")
        else:
            entry.config(show="*")
            
    def export_chat_history(self):
        """Export chat history to file."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            messagebox.showinfo("Export", f"Chat history would be exported to:\n{filename}")
            
    def clear_all_data(self):
        """Clear all application data."""
        if messagebox.askyesno("Clear Data", "Are you sure you want to clear all chat history and settings?"):
            messagebox.showinfo("Clear Data", "All data would be cleared (not implemented yet)")
            
    def load_current_settings(self):
        """Load current settings into the form."""
        # Settings are already loaded in create_widgets
        pass
        
    def validate_settings(self) -> bool:
        """Validate settings before applying."""
        try:
            # Validate numeric fields
            timeout = int(self.request_timeout.get())
            if timeout <= 0:
                raise ValueError("Request timeout must be positive")
                
            tokens = int(self.max_tokens.get())
            if tokens <= 0:
                raise ValueError("Max tokens must be positive")
                
            history = int(self.max_chat_history.get())
            if history <= 0:
                raise ValueError("Max chat history must be positive")
                
            interval = int(self.auto_save_interval.get())
            if interval <= 0:
                raise ValueError("Auto save interval must be positive")
                
            return True
            
        except ValueError as e:
            messagebox.showerror("Validation Error", str(e))
            return False
            
    def apply_settings(self):
        """Apply settings (would save to .env file)."""
        if not self.validate_settings():
            return False
            
        # In a real implementation, we would save these to .env file
        settings_to_save = {
            "DEEPSEEK_API_KEY": self.deepseek_api_key.get(),
            "DEEPSEEK_BASE_URL": self.deepseek_base_url.get(),
            "OLLAMA_HOST": self.ollama_host.get(),
            "OLLAMA_DEFAULT_MODEL": self.ollama_default_model.get(),
            "DEFAULT_PROVIDER": self.default_provider.get(),
            "DEFAULT_THEME": self.default_theme.get(),
            "DEBUG": str(self.debug_mode.get()).lower(),
            "REQUEST_TIMEOUT": self.request_timeout.get(),
            "MAX_TOKENS": self.max_tokens.get(),
            "MAX_CHAT_HISTORY": self.max_chat_history.get(),
            "AUTO_SAVE_INTERVAL": self.auto_save_interval.get(),
            "LOG_LEVEL": self.log_level.get(),
            "LOG_TO_FILE": str(self.log_to_file_var.get()).lower(),
            "LOG_FILE_PATH": self.log_file_path.get(),
            "LOG_CHAT_HISTORY": str(self.log_chat_history_var.get()).lower(),
        }
        
        # For now, just show what would be saved
        messagebox.showinfo(
            "Settings Applied",
            "Settings have been applied!\n\n" +
            "In a full implementation, these would be saved to .env file:\n" +
            "\n".join([f"{k}={v}" for k, v in settings_to_save.items() if v])
        )
        
        return True
    
    def on_theme_preview(self, event=None):
        """Handle theme selection for live preview."""
        try:
            selected_theme = self.default_theme.get()
            if selected_theme:
                theme_manager = get_theme_manager()
                theme_manager.set_theme(selected_theme)
                # Apply theme to this dialog using recursive method
                theme_manager._apply_theme_recursive(self.dialog)
        except Exception as e:
            logging.error(f"Error previewing theme: {e}")
        
    def on_ok(self):
        """Handle OK button."""
        if self.apply_settings():
            self.result = "ok"
            self.dialog.destroy()
            
    def on_apply(self):
        """Handle Apply button."""
        self.apply_settings()
        
    def on_cancel(self):
        """Handle Cancel button."""
        self.result = "cancel"
        self.dialog.destroy()
        
    def show(self) -> Optional[str]:
        """Show dialog and return result."""
        self.dialog.wait_window()
        return self.result


def show_settings_dialog(parent=None):
    """Show settings dialog."""
    if parent is None:
        # Create temporary root for testing
        root = tk.Tk()
        root.withdraw()
        parent = root
        
    dialog = SettingsDialog(parent)
    result = dialog.show()
    
    if parent.winfo_class() == "Tk" and not parent.winfo_viewable():
        parent.destroy()
        
    return result


if __name__ == "__main__":
    # Test the settings dialog
    result = show_settings_dialog()
    print(f"Dialog result: {result}")
