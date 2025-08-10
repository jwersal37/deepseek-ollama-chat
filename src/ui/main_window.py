"""
Main application window for DeepSeek-Ollama Chat

This module provides the main tkinter-based GUI for the chat application.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import asyncio
import threading
from datetime import datetime
from typing import Optional, List
import logging
import time

# Import our core components
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import get_config
from models.model_manager import ModelManager, get_model_manager
from models.base_client import ChatMessage, ModelProvider
from utils.logging_config import setup_logging, log_chat, log_performance, log_provider_switch, log_user_action, log_error
from ui.themes import get_theme_manager, initialize_theme_system


class ChatWindow:
    """Main chat window application."""
    
    def __init__(self):
        """Initialize the chat window."""
        # Setup logging first
        setup_logging()
        
        self.config = get_config()
        self.model_manager = get_model_manager()
        
        # Initialize theme system
        initialize_theme_system(self.config.theme_config_path)
        self.theme_manager = get_theme_manager()
        
        # Set initial theme from config
        self.theme_manager.set_theme(self.config.default_theme)
        
        # Chat history
        self.chat_history: List[ChatMessage] = []
        
        # Performance tracking
        self.last_message_time = None
        
        # UI Components
        self.root = tk.Tk()
        self.setup_window()
        self.create_widgets()
        self.apply_theme()
        
        # Register for theme changes
        self.theme_manager.register_theme_change_callback(self.on_theme_changed)
        
        # Initialize model manager in background
        self.init_task = None
        self.loop = None
        self.setup_async()
        
        # Log startup
        log_user_action("Application Started", 
                        theme=self.config.default_theme,
                        default_provider=self.config.default_provider)
        
    def setup_window(self):
        """Setup main window properties."""
        self.root.title(self.config.app_name)
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Center window on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - self.root.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - self.root.winfo_height()) // 2
        self.root.geometry(f"+{x}+{y}")
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def apply_theme(self):
        """Apply current theme to all UI components."""
        if not self.theme_manager:
            return
            
        # Apply theme to main window
        self.theme_manager.apply_theme_to_window(self.root)
        
        # Apply theme to specific components if they exist
        if hasattr(self, 'chat_display'):
            self.theme_manager.apply_theme_to_widget(self.chat_display, 'scrolledtext')
        if hasattr(self, 'user_input'):
            self.theme_manager.apply_theme_to_widget(self.user_input, 'entry')
        if hasattr(self, 'send_button'):
            self.theme_manager.apply_theme_to_widget(self.send_button, 'button')
            
        # Force update
        self.root.update_idletasks()
        
    def on_theme_changed(self, new_theme):
        """Handle theme change events."""
        logging.info(f"Theme changed to: {new_theme.name}")
        self.apply_theme()
    
    def setup_styles(self):
        """Setup UI styles and themes (legacy method - now uses theme system)."""
        # This method now delegates to the theme system
        self.apply_theme()
        
    def create_widgets(self):
        """Create and arrange GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, style="Chat.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create toolbar
        self.create_toolbar(main_frame)
        
        # Create chat area
        self.create_chat_area(main_frame)
        
        # Create input area
        self.create_input_area(main_frame)
        
        # Create status bar
        self.create_status_bar(main_frame)
        
    def create_toolbar(self, parent):
        """Create toolbar with provider selection and settings."""
        toolbar_frame = ttk.Frame(parent, style="Toolbar.TFrame")
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Provider selection
        ttk.Label(toolbar_frame, text="Provider:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.provider_var = tk.StringVar(value=self.config.default_provider)
        self.provider_combo = ttk.Combobox(
            toolbar_frame, 
            textvariable=self.provider_var,
            values=["ollama", "deepseek"],
            state="readonly",
            width=10
        )
        self.provider_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.provider_combo.bind("<<ComboboxSelected>>", self.on_provider_change)
        
        # Model selection
        ttk.Label(toolbar_frame, text="Model:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(
            toolbar_frame,
            textvariable=self.model_var,
            state="readonly",
            width=20
        )
        self.model_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.model_combo.bind("<<ComboboxSelected>>", self.on_model_change)
        
        # Buttons
        ttk.Button(
            toolbar_frame, 
            text="Clear Chat", 
            command=self.clear_chat
        ).pack(side=tk.RIGHT, padx=(5, 0))
        
        ttk.Button(
            toolbar_frame, 
            text="Settings", 
            command=self.show_settings
        ).pack(side=tk.RIGHT, padx=(5, 0))
        
        ttk.Button(
            toolbar_frame, 
            text="Refresh", 
            command=self.refresh_models
        ).pack(side=tk.RIGHT, padx=(5, 0))
        
    def create_chat_area(self, parent):
        """Create the main chat display area."""
        chat_frame = ttk.Frame(parent)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Chat display with scrollbar
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Consolas", 10),
            bg="#f8f9fa" if self.config.default_theme == "light" else "#2d2d2d",
            fg="#212529" if self.config.default_theme == "light" else "#ffffff",
            selectbackground="#007bff",
            relief=tk.FLAT,
            borderwidth=1
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for different message types
        self.chat_display.tag_configure("user", foreground="#007bff", font=("Consolas", 10, "bold"))
        self.chat_display.tag_configure("assistant", foreground="#28a745", font=("Consolas", 10, "bold"))
        self.chat_display.tag_configure("system", foreground="#6c757d", font=("Consolas", 9, "italic"))
        self.chat_display.tag_configure("timestamp", foreground="#6c757d", font=("Consolas", 8))
        
    def create_input_area(self, parent):
        """Create message input area."""
        input_frame = ttk.Frame(parent)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Input text area
        self.message_entry = tk.Text(
            input_frame,
            height=3,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#ffffff" if self.config.default_theme == "light" else "#404040",
            fg="#000000" if self.config.default_theme == "light" else "#ffffff",
            relief=tk.FLAT,
            borderwidth=1
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Bind Enter key (Ctrl+Enter for new line)
        self.message_entry.bind("<Return>", self.on_enter_key)
        self.message_entry.bind("<Control-Return>", self.insert_newline)
        
        # Send button
        self.send_button = ttk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            width=10
        )
        self.send_button.pack(side=tk.RIGHT)
        
    def create_status_bar(self, parent):
        """Create status bar."""
        self.status_frame = ttk.Frame(parent, style="Toolbar.TFrame")
        self.status_frame.pack(fill=tk.X)
        
        self.status_label = ttk.Label(
            self.status_frame, 
            text="Initializing...",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(side=tk.LEFT)
        
        # Connection indicators
        self.connection_frame = ttk.Frame(self.status_frame)
        self.connection_frame.pack(side=tk.RIGHT)
        
        self.deepseek_indicator = ttk.Label(
            self.connection_frame, 
            text="DeepSeek: ●", 
            foreground="gray"
        )
        self.deepseek_indicator.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.ollama_indicator = ttk.Label(
            self.connection_frame, 
            text="Ollama: ●", 
            foreground="gray"
        )
        self.ollama_indicator.pack(side=tk.RIGHT, padx=(10, 0))
        
    def setup_async(self):
        """Setup async event loop for background operations."""
        def run_async_loop():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            # Initialize model manager
            self.init_task = self.loop.create_task(self.initialize_models())
            
            try:
                self.loop.run_forever()
            except Exception as e:
                logging.error(f"Async loop error: {e}")
            finally:
                self.loop.close()
        
        self.async_thread = threading.Thread(target=run_async_loop, daemon=True)
        self.async_thread.start()
        
        # Check initialization status periodically
        self.root.after(1000, self.check_initialization)
        
    async def initialize_models(self):
        """Initialize model manager and update UI."""
        try:
            self.update_status("Initializing AI providers...")
            start_time = time.time()
            
            # Initialize model manager
            init_results = await self.model_manager.initialize()
            
            # Log initialization results
            init_time = time.time() - start_time
            log_performance("Model Initialization", init_time, 
                          providers_initialized=list([p.value for p in init_results.keys()]),
                          success_count=sum(init_results.values()))
            
            for provider, success in init_results.items():
                if success:
                    log_user_action("Provider Initialized", provider=provider.value)
                else:
                    log_error(Exception(f"Failed to initialize {provider.value}"), 
                             operation="provider_initialization",
                             provider=provider.value)
            
            # Update connection indicators
            self.root.after(0, self.update_connection_status, init_results)
            
            # Load available models
            await self.load_available_models()
            
            # Set default provider
            if self.config.default_provider in [p.value for p in self.model_manager.get_available_providers()]:
                await self.model_manager.switch_provider(self.config.default_provider)
                self.root.after(0, self.update_active_model)
                log_user_action("Default Provider Set", 
                               provider=self.config.default_provider)
            
            self.update_status("Ready")
            
        except Exception as e:
            log_error(e, operation="model_initialization")
            logging.error(f"Model initialization error: {e}")
            self.update_status(f"Initialization failed: {e}")
        
    def check_initialization(self):
        """Check if initialization is complete."""
        if self.init_task and self.init_task.done():
            try:
                self.init_task.result()  # Raise any exceptions
            except Exception as e:
                messagebox.showerror("Initialization Error", f"Failed to initialize: {e}")
        else:
            # Check again in 1 second
            self.root.after(1000, self.check_initialization)
            
    def update_status(self, message: str):
        """Update status bar message."""
        def update():
            self.status_label.config(text=message)
        self.root.after(0, update)
        
    def update_connection_status(self, init_results: dict):
        """Update connection indicator colors."""
        # Update DeepSeek indicator
        if init_results.get(ModelProvider.DEEPSEEK, False):
            self.deepseek_indicator.config(foreground="green")
        else:
            self.deepseek_indicator.config(foreground="red")
            
        # Update Ollama indicator
        if init_results.get(ModelProvider.OLLAMA, False):
            self.ollama_indicator.config(foreground="green")
        else:
            self.ollama_indicator.config(foreground="red")
            
    async def load_available_models(self):
        """Load available models for current provider."""
        try:
            all_models = await self.model_manager.get_all_models()
            
            def update_ui():
                # Update provider combo
                available_providers = [p.value for p in self.model_manager.get_available_providers()]
                self.provider_combo["values"] = available_providers
                
                # Update model combo for current provider
                current_provider = self.provider_var.get()
                if current_provider in all_models:
                    model_names = [model.name for model in all_models[current_provider]]
                    self.model_combo["values"] = model_names
                    if model_names:
                        self.model_var.set(model_names[0])
            
            self.root.after(0, update_ui)
            
        except Exception as e:
            logging.error(f"Failed to load models: {e}")
            
    def update_active_model(self):
        """Update UI to reflect active model."""
        if self.model_manager.active_provider:
            self.provider_var.set(self.model_manager.active_provider.value)
        if self.model_manager.active_model:
            self.model_var.set(self.model_manager.active_model)
            
    def on_provider_change(self, event=None):
        """Handle provider selection change."""
        provider = self.provider_var.get()
        if provider:
            # Switch provider in background
            if self.loop and not self.loop.is_closed():
                asyncio.run_coroutine_threadsafe(
                    self.switch_provider_async(provider), 
                    self.loop
                )
                
    async def switch_provider_async(self, provider: str):
        """Switch provider asynchronously."""
        old_provider = self.model_manager.get_active_provider()
        old_model = self.model_manager.get_current_model()
        
        try:
            self.update_status(f"Switching to {provider}...")
            success = await self.model_manager.switch_provider(provider)
            
            # Log the provider switch
            log_provider_switch(
                old_provider.value if old_provider else None,
                provider,
                old_model,
                self.model_manager.get_current_model() or "unknown",
                success
            )
            
            if success:
                await self.load_available_models()
                self.root.after(0, self.update_active_model)
                self.update_status(f"Switched to {provider}")
                log_user_action("Provider Switched", 
                               new_provider=provider,
                               new_model=self.model_manager.get_current_model())
            else:
                self.update_status(f"Failed to switch to {provider}")
                
        except Exception as e:
            log_error(e, operation="switch_provider", 
                     old_provider=old_provider, new_provider=provider)
            logging.error(f"Provider switch error: {e}")
            self.update_status(f"Error switching provider: {e}")
            
    def on_model_change(self, event=None):
        """Handle model selection change."""
        model = self.model_var.get()
        provider = self.provider_var.get()
        
        if model and provider and self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.switch_model_async(provider, model),
                self.loop
            )
            
    async def switch_model_async(self, provider: str, model: str):
        """Switch model asynchronously."""
        old_provider = self.model_manager.get_active_provider()
        old_model = self.model_manager.get_current_model()
        
        try:
            success = await self.model_manager.switch_provider(provider, model)
            
            # Log the model switch
            log_provider_switch(
                old_provider.value if old_provider else None,
                provider,
                old_model,
                model,
                success
            )
            
            if success:
                self.update_status(f"Using {provider}: {model}")
                log_user_action("Model Switched", 
                               provider=provider,
                               new_model=model)
            else:
                self.update_status(f"Failed to switch to {model}")
        except Exception as e:
            log_error(e, operation="switch_model", 
                     provider=provider, model=model)
            logging.error(f"Model switch error: {e}")
            
    def on_enter_key(self, event):
        """Handle Enter key press."""
        self.send_message()
        return "break"  # Prevent default behavior
        
    def insert_newline(self, event):
        """Insert newline on Ctrl+Enter."""
        self.message_entry.insert(tk.INSERT, "\n")
        return "break"
        
    def send_message(self):
        """Send user message."""
        message_text = self.message_entry.get("1.0", tk.END).strip()
        
        if not message_text:
            return
            
        # Clear input
        self.message_entry.delete("1.0", tk.END)
        
        # Add to chat display
        self.add_message_to_chat("user", message_text)
        
        # Send to AI in background
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.send_message_async(message_text),
                self.loop
            )
            
    async def send_message_async(self, message_text: str):
        """Send message to AI asynchronously."""
        start_time = time.time()
        
        try:
            self.update_status("Thinking...")
            self.root.after(0, lambda: self.send_button.config(state="disabled"))
            
            # Log user message
            log_chat("user", message_text)
            log_user_action("Message Sent", 
                           provider=self.model_manager.get_active_provider(),
                           model=self.model_manager.get_current_model(),
                           message_length=len(message_text))
            
            # Create message
            user_message = ChatMessage("user", message_text)
            self.chat_history.append(user_message)
            
            # Get recent history for context
            recent_history = self.chat_history[-self.config.max_chat_history:]
            
            # Send to AI
            response = await self.model_manager.chat(recent_history)
            
            # Calculate response time
            response_time = time.time() - start_time
            
            # Log performance
            log_performance("Chat Response", response_time,
                          provider=self.model_manager.get_active_provider(),
                          model=self.model_manager.get_current_model(),
                          response_length=len(response.content),
                          history_length=len(recent_history))
            
            # Log AI response
            log_chat("assistant", response.content, 
                    response_time=response_time,
                    provider=self.model_manager.get_active_provider())
            
            # Add response to history and display
            self.chat_history.append(response)
            self.root.after(0, lambda: self.add_message_to_chat("assistant", response.content))
            
            self.update_status(f"Ready (Response: {response_time:.1f}s)")
            
        except Exception as e:
            error_time = time.time() - start_time
            log_error(e, 
                     operation="send_message",
                     provider=self.model_manager.get_active_provider(),
                     model=self.model_manager.get_current_model(),
                     duration=error_time)
            
            logging.error(f"Chat error: {e}")
            error_msg = f"Error: {e}"
            self.root.after(0, lambda: self.add_message_to_chat("system", error_msg))
            self.update_status("Error occurred")
            
        finally:
            self.root.after(0, lambda: self.send_button.config(state="normal"))
            
    def add_message_to_chat(self, role: str, content: str):
        """Add message to chat display."""
        self.chat_display.config(state=tk.NORMAL)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        
        # Add role
        role_display = role.capitalize()
        if role == "user":
            role_display = "You"
        elif role == "assistant":
            provider = self.model_manager.active_provider.value if self.model_manager.active_provider else "AI"
            model = self.model_manager.active_model or "Unknown"
            role_display = f"{provider.title()} ({model})"
            
        self.chat_display.insert(tk.END, f"{role_display}: ", role)
        
        # Add content
        self.chat_display.insert(tk.END, f"{content}\n\n")
        
        # Scroll to bottom
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
    def clear_chat(self):
        """Clear chat history."""
        self.chat_history.clear()
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete("1.0", tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.update_status("Chat cleared")
        
    def refresh_models(self):
        """Refresh available models."""
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.load_available_models(),
                self.loop
            )
            self.update_status("Models refreshed")
            
    def show_settings(self):
        """Show settings dialog."""
        try:
            from ui.settings_dialog import SettingsDialog
            
            dialog = SettingsDialog(self.root)
            result = dialog.show()
            
            if result == "ok":
                self.update_status("Settings saved - restart may be required")
            
        except Exception as e:
            logging.error(f"Settings dialog error: {e}")
            messagebox.showerror("Settings Error", f"Failed to open settings: {e}")
        
    def on_closing(self):
        """Handle application closing."""
        try:
            # Stop async loop
            if self.loop and not self.loop.is_closed():
                self.loop.call_soon_threadsafe(self.loop.stop)
                
            # Close model manager
            if self.model_manager and self.loop:
                asyncio.run_coroutine_threadsafe(
                    self.model_manager.close(),
                    self.loop
                )
                
        except Exception as e:
            logging.error(f"Cleanup error: {e}")
        finally:
            self.root.destroy()
            
    def run(self):
        """Start the application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    logging.basicConfig(level=logging.INFO)
    
    try:
        app = ChatWindow()
        app.run()
    except Exception as e:
        logging.error(f"Application error: {e}")
        messagebox.showerror("Application Error", f"Failed to start application: {e}")


if __name__ == "__main__":
    main()
