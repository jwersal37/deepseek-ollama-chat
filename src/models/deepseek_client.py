"""
DeepSeek API client implementation

This module provides a client for interacting with DeepSeek's cloud API.
"""

import logging
import asyncio
import json
from typing import List, Optional, AsyncGenerator, Dict, Any
from datetime import datetime

import aiohttp
import requests

from models.base_client import (
    BaseChatClient, 
    ChatMessage, 
    ModelInfo, 
    ModelProvider,
    ChatClientError,
    ConnectionError,
    AuthenticationError,
    ModelNotFoundError,
    RateLimitError
)
from config.settings import get_config

class DeepSeekClient(BaseChatClient):
    """Client for DeepSeek API."""
    
    def __init__(self):
        """Initialize DeepSeek client."""
        super().__init__(ModelProvider.DEEPSEEK)
        self.config = get_config()
        self.api_key = self.config.deepseek_api_key
        self.base_url = self.config.deepseek_base_url
        self.session = None
        
        # DeepSeek available models (as of current knowledge)
        self.known_models = [
            ModelInfo(
                name="deepseek-chat",
                provider=ModelProvider.DEEPSEEK,
                description="DeepSeek's primary chat model",
                context_length=32768
            ),
            ModelInfo(
                name="deepseek-coder",
                provider=ModelProvider.DEEPSEEK,
                description="DeepSeek's specialized coding model",
                context_length=16384
            )
        ]
        
    async def initialize(self) -> bool:
        """Initialize the DeepSeek client and test connectivity."""
        if not self.api_key:
            logging.error("DeepSeek API key not provided")
            return False
        
        try:
            # Create aiohttp session with proper headers
            self.session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": f"{self.config.app_name}/{self.config.app_version}"
                },
                timeout=aiohttp.ClientTimeout(total=self.config.request_timeout)
            )
            
            # Test connectivity
            if await self.health_check():
                self.available_models = self.known_models
                self.current_model = "deepseek-chat"  # Default model
                logging.info(f"DeepSeek client initialized with {len(self.available_models)} models")
                return True
            else:
                return False
                
        except Exception as e:
            logging.error(f"Failed to initialize DeepSeek client: {e}")
            return False
    
    async def list_models(self) -> List[ModelInfo]:
        """Get list of available DeepSeek models."""
        if not self.session:
            raise ConnectionError("Client not initialized")
        
        try:
            # For now, return known models. In future, could query API for dynamic list
            self.available_models = self.known_models
            return self.available_models
            
        except Exception as e:
            raise ConnectionError(f"Failed to list DeepSeek models: {e}")
    
    async def chat(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> ChatMessage:
        """Send chat messages and get response from DeepSeek API."""
        if not self.session:
            raise ConnectionError("Client not initialized")
        
        model_name = model or self.current_model
        if not model_name:
            raise ModelNotFoundError("No model specified and no default model set")
        
        try:
            # Convert ChatMessage objects to DeepSeek API format
            api_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            # Prepare request payload
            payload = {
                "model": model_name,
                "messages": api_messages,
                "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
                "temperature": kwargs.get("temperature", 0.7),
                "stream": False
            }
            
            # Send request to DeepSeek API
            async with self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload
            ) as response:
                
                if response.status == 401:
                    raise AuthenticationError("Invalid API key")
                elif response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    error_text = await response.text()
                    raise ChatClientError(f"API request failed: {response.status} - {error_text}")
                
                result = await response.json()
                
                # Extract response content
                if 'choices' not in result or not result['choices']:
                    raise ChatClientError("No response choices returned")
                
                content = result['choices'][0]['message']['content']
                
                return ChatMessage(
                    role="assistant",
                    content=content,
                    timestamp=datetime.now().isoformat(),
                    model=model_name
                )
                
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Network error: {e}")
        except Exception as e:
            if isinstance(e, ChatClientError):
                raise
            raise ChatClientError(f"DeepSeek chat failed: {e}")
    
    async def chat_stream(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Send chat messages and get streaming response from DeepSeek API."""
        if not self.session:
            raise ConnectionError("Client not initialized")
        
        model_name = model or self.current_model
        if not model_name:
            raise ModelNotFoundError("No model specified and no default model set")
        
        try:
            # Convert ChatMessage objects to DeepSeek API format
            api_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            # Prepare request payload for streaming
            payload = {
                "model": model_name,
                "messages": api_messages,
                "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
                "temperature": kwargs.get("temperature", 0.7),
                "stream": True
            }
            
            # Send streaming request to DeepSeek API
            async with self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload
            ) as response:
                
                if response.status == 401:
                    raise AuthenticationError("Invalid API key")
                elif response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    error_text = await response.text()
                    raise ChatClientError(f"API request failed: {response.status} - {error_text}")
                
                # Process streaming response
                async for line in response.content:
                    line = line.decode('utf-8').strip()
                    
                    if line.startswith('data: '):
                        data = line[6:]  # Remove 'data: ' prefix
                        
                        if data == '[DONE]':
                            break
                        
                        try:
                            chunk = json.loads(data)
                            if 'choices' in chunk and chunk['choices']:
                                delta = chunk['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    yield delta['content']
                        except json.JSONDecodeError:
                            continue  # Skip malformed JSON
                            
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Network error: {e}")
        except Exception as e:
            if isinstance(e, ChatClientError):
                raise
            raise ChatClientError(f"DeepSeek streaming chat failed: {e}")
    
    async def health_check(self) -> bool:
        """Check if DeepSeek API is available and healthy."""
        if not self.session:
            return False
        
        try:
            # Check models endpoint first (doesn't cost credits)
            async with self.session.get(f"{self.base_url}/models") as response:
                if response.status == 200:
                    logging.info("DeepSeek API accessible - models endpoint working")
                    return True
                elif response.status == 401:
                    logging.error("DeepSeek API key is invalid")
                    return False
                else:
                    logging.warning(f"DeepSeek API returned status {response.status}")
                    return False
                    
        except Exception as e:
            logging.warning(f"DeepSeek health check failed: {e}")
            return False
    
    async def close(self):
        """Close the HTTP session."""
        if self.session:
            await self.session.close()
            self.session = None
    
    def __del__(self):
        """Cleanup when object is destroyed."""
        if self.session:
            # Note: This is not ideal for async cleanup, but serves as a fallback
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self.close())
            except RuntimeError:
                pass  # Event loop not available
