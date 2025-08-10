"""
Model manager for coordinating different AI clients

This module provides a unified interface for managing and switching between
different AI model providers (DeepSeek, Ollama).
"""

import logging
import asyncio
from typing import Dict, List, Optional, Union
from enum import Enum

from models.base_client import BaseChatClient, ChatMessage, ModelInfo, ModelProvider
from models.deepseek_client import DeepSeekClient
from models.ollama_client import OllamaClient
from config.settings import get_config

class ModelManager:
    """Manages multiple AI model clients and provides unified interface."""
    
    def __init__(self):
        """Initialize model manager."""
        self.config = get_config()
        self.clients: Dict[ModelProvider, BaseChatClient] = {}
        self.active_client: Optional[BaseChatClient] = None
        self.active_provider: Optional[ModelProvider] = None
        
    async def initialize(self) -> Dict[ModelProvider, bool]:
        """
        Initialize all available clients.
        
        Returns:
            Dict mapping each provider to its initialization success status
        """
        results = {}
        
        # Initialize DeepSeek client if API key available
        if self.config.deepseek_api_key:
            try:
                deepseek_client = DeepSeekClient()
                if await deepseek_client.initialize():
                    self.clients[ModelProvider.DEEPSEEK] = deepseek_client
                    results[ModelProvider.DEEPSEEK] = True
                    logging.info("DeepSeek client initialized successfully")
                else:
                    results[ModelProvider.DEEPSEEK] = False
                    logging.warning("DeepSeek client initialization failed")
            except Exception as e:
                results[ModelProvider.DEEPSEEK] = False
                logging.error(f"DeepSeek client initialization error: {e}")
        else:
            results[ModelProvider.DEEPSEEK] = False
            logging.info("DeepSeek API key not provided, skipping initialization")
        
        # Initialize Ollama client
        try:
            ollama_client = OllamaClient()
            if await ollama_client.initialize():
                self.clients[ModelProvider.OLLAMA] = ollama_client
                results[ModelProvider.OLLAMA] = True
                logging.info("Ollama client initialized successfully")
            else:
                results[ModelProvider.OLLAMA] = False
                logging.warning("Ollama client initialization failed")
        except Exception as e:
            results[ModelProvider.OLLAMA] = False
            logging.error(f"Ollama client initialization error: {e}")
        
        # Set default active client based on configuration
        await self._set_default_client()
        
        return results
    
    async def _set_default_client(self):
        """Set the default active client based on configuration."""
        default_provider_str = self.config.default_provider.lower()
        
        # Try to set the configured default provider
        if default_provider_str == "deepseek" and ModelProvider.DEEPSEEK in self.clients:
            await self.switch_provider(ModelProvider.DEEPSEEK)
        elif default_provider_str == "ollama" and ModelProvider.OLLAMA in self.clients:
            await self.switch_provider(ModelProvider.OLLAMA)
        else:
            # Fall back to any available client
            if ModelProvider.OLLAMA in self.clients:
                await self.switch_provider(ModelProvider.OLLAMA)
            elif ModelProvider.DEEPSEEK in self.clients:
                await self.switch_provider(ModelProvider.DEEPSEEK)
    
    async def switch_provider(self, provider: Union[ModelProvider, str], model: Optional[str] = None) -> bool:
        """
        Switch to a different provider.
        
        Args:
            provider: The provider to switch to (ModelProvider enum or string)
            model: Optional specific model to use
            
        Returns:
            True if switch was successful, False otherwise
        """
        # Convert string to ModelProvider if needed
        if isinstance(provider, str):
            try:
                provider = ModelProvider(provider)
            except ValueError:
                logging.error(f"Invalid provider name: {provider}")
                return False
        
        if provider not in self.clients:
            logging.warning(f"Provider {provider.value} not available")
            return False
        
        self.active_client = self.clients[provider]
        self.active_provider = provider
        
        # Set specific model if provided
        if model and hasattr(self.active_client, 'current_model'):
            self.active_client.current_model = model
            self.active_model = model
        elif hasattr(self.active_client, 'current_model') and self.active_client.current_model:
            self.active_model = self.active_client.current_model
        else:
            # Default to first available model
            models = await self.active_client.list_models()
            if models:
                self.active_model = models[0].name
                if hasattr(self.active_client, 'current_model'):
                    self.active_client.current_model = self.active_model
        
        logging.info(f"Switched to provider: {provider.value}, model: {self.active_model}")
        return True
    
    def get_available_providers(self) -> List[ModelProvider]:
        """Get list of available providers."""
        return list(self.clients.keys())
    
    def get_active_provider(self) -> Optional[ModelProvider]:
        """Get currently active provider."""
        return self.active_provider
    
    async def get_all_models(self) -> Dict[ModelProvider, List[ModelInfo]]:
        """Get all available models from all providers."""
        all_models = {}
        
        for provider, client in self.clients.items():
            try:
                models = await client.list_models()
                all_models[provider] = models
            except Exception as e:
                logging.error(f"Failed to get models from {provider.value}: {e}")
                all_models[provider] = []
        
        return all_models
    
    async def get_active_models(self) -> List[ModelInfo]:
        """Get available models from the active provider."""
        if not self.active_client:
            return []
        
        try:
            return await self.active_client.list_models()
        except Exception as e:
            logging.error(f"Failed to get models from active provider: {e}")
            return []
    
    def set_model(self, model_name: str) -> bool:
        """
        Set the model for the active provider.
        
        Args:
            model_name: Name of the model to use
            
        Returns:
            True if model was set successfully
        """
        if not self.active_client:
            return False
        
        return self.active_client.set_model(model_name)
    
    def get_current_model(self) -> Optional[str]:
        """Get the currently selected model."""
        if not self.active_client:
            return None
        
        return self.active_client.get_current_model()
    
    async def chat(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> ChatMessage:
        """
        Send chat messages using the active provider.
        
        Args:
            messages: List of chat messages
            model: Optional model name to use
            **kwargs: Additional model-specific parameters
            
        Returns:
            Assistant's response message
        """
        if not self.active_client:
            raise RuntimeError("No active client available")
        
        return await self.active_client.chat(messages, model, **kwargs)
    
    async def chat_stream(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ):
        """
        Send chat messages and get streaming response using the active provider.
        
        Args:
            messages: List of chat messages
            model: Optional model name to use
            **kwargs: Additional model-specific parameters
            
        Yields:
            Chunks of the response as they arrive
        """
        if not self.active_client:
            raise RuntimeError("No active client available")
        
        # Call the chat_stream method which returns an async generator
        async for chunk in self.active_client.chat_stream(messages, model, **kwargs):
            yield chunk
    
    async def health_check_all(self) -> Dict[ModelProvider, bool]:
        """Check health of all providers."""
        results = {}
        
        for provider, client in self.clients.items():
            try:
                results[provider] = await client.health_check()
            except Exception as e:
                logging.error(f"Health check failed for {provider.value}: {e}")
                results[provider] = False
        
        return results
    
    async def health_check_active(self) -> bool:
        """Check health of active provider."""
        if not self.active_client:
            return False
        
        try:
            return await self.active_client.health_check()
        except Exception as e:
            logging.error(f"Health check failed for active provider: {e}")
            return False
    
    def get_status(self) -> Dict:
        """Get overall status of the model manager."""
        return {
            "active_provider": self.active_provider.value if self.active_provider else None,
            "active_model": self.get_current_model(),
            "available_providers": [p.value for p in self.get_available_providers()],
            "total_clients": len(self.clients)
        }
    
    async def close(self):
        """Close all clients and cleanup resources."""
        for client in self.clients.values():
            try:
                if hasattr(client, 'close') and callable(getattr(client, 'close')):
                    await client.close()
            except Exception as e:
                logging.error(f"Error closing client: {e}")
        
        self.clients.clear()
        self.active_client = None
        self.active_provider = None

# Global model manager instance
model_manager = ModelManager()

def get_model_manager() -> ModelManager:
    """Get the global model manager instance."""
    return model_manager
