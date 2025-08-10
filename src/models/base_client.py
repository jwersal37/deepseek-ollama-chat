"""
Base client interface for AI model providers

This module defines the abstract base class that all AI model clients
must implement, ensuring consistent interface across different providers.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, AsyncGenerator
from dataclasses import dataclass
from enum import Enum

class ModelProvider(Enum):
    """Available AI model providers."""
    DEEPSEEK = "deepseek"
    OLLAMA = "ollama"

@dataclass
class ChatMessage:
    """Represents a single chat message."""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: Optional[str] = None
    model: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        result = {
            "role": self.role,
            "content": self.content
        }
        if self.timestamp:
            result["timestamp"] = self.timestamp
        if self.model:
            result["model"] = self.model
        return result

@dataclass
class ModelInfo:
    """Information about an available model."""
    name: str
    provider: ModelProvider
    description: Optional[str] = None
    size: Optional[str] = None
    context_length: Optional[int] = None
    
class BaseChatClient(ABC):
    """Abstract base class for AI chat clients."""
    
    def __init__(self, provider: ModelProvider):
        """
        Initialize the client.
        
        Args:
            provider: The model provider type
        """
        self.provider = provider
        self.available_models: List[ModelInfo] = []
        self.current_model: Optional[str] = None
    
    @abstractmethod
    async def initialize(self) -> bool:
        """
        Initialize the client and test connectivity.
        
        Returns:
            True if initialization successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def list_models(self) -> List[ModelInfo]:
        """
        Get list of available models.
        
        Returns:
            List of available models
        """
        pass
    
    @abstractmethod
    async def chat(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> ChatMessage:
        """
        Send chat messages and get response.
        
        Args:
            messages: List of chat messages
            model: Optional model name to use
            **kwargs: Additional model-specific parameters
            
        Returns:
            Assistant's response message
        """
        pass
    
    @abstractmethod
    async def chat_stream(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """
        Send chat messages and get streaming response.
        
        Args:
            messages: List of chat messages
            model: Optional model name to use
            **kwargs: Additional model-specific parameters
            
        Yields:
            Chunks of the response as they arrive
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the service is available and healthy.
        
        Returns:
            True if service is healthy, False otherwise
        """
        pass
    
    def set_model(self, model_name: str) -> bool:
        """
        Set the current model to use.
        
        Args:
            model_name: Name of the model to use
            
        Returns:
            True if model was set successfully
        """
        if any(model.name == model_name for model in self.available_models):
            self.current_model = model_name
            return True
        return False
    
    def get_current_model(self) -> Optional[str]:
        """Get the currently selected model."""
        return self.current_model
    
    def get_provider_name(self) -> str:
        """Get the provider name."""
        return self.provider.value

class ChatClientError(Exception):
    """Base exception for chat client errors."""
    pass

class ConnectionError(ChatClientError):
    """Raised when unable to connect to the service."""
    pass

class AuthenticationError(ChatClientError):
    """Raised when authentication fails."""
    pass

class ModelNotFoundError(ChatClientError):
    """Raised when requested model is not available."""
    pass

class RateLimitError(ChatClientError):
    """Raised when rate limit is exceeded."""
    pass
