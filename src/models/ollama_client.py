"""
Ollama client implementation for local AI models

This module provides a client for interacting with Ollama-hosted local AI models.
"""

import logging
import asyncio
from typing import List, Optional, AsyncGenerator, Dict, Any
from datetime import datetime

import ollama
from ollama import AsyncClient

from models.base_client import (
    BaseChatClient, 
    ChatMessage, 
    ModelInfo, 
    ModelProvider,
    ChatClientError,
    ConnectionError,
    ModelNotFoundError
)
from config.settings import get_config

class OllamaClient(BaseChatClient):
    """Client for Ollama local AI models."""
    
    def __init__(self):
        """Initialize Ollama client."""
        super().__init__(ModelProvider.OLLAMA)
        self.config = get_config()
        self.client = None
        self.host = self.config.ollama_host
        
    async def initialize(self) -> bool:
        """Initialize the Ollama client and test connectivity."""
        try:
            self.client = AsyncClient(host=self.host)
            
            # Test connectivity by trying to list models
            await self.list_models()
            
            # Set default model if available
            default_model = self.config.ollama_default_model
            if default_model and any(m.name == default_model for m in self.available_models):
                self.current_model = default_model
            elif self.available_models:
                # Use first available model if default not found
                self.current_model = self.available_models[0].name
            
            logging.info(f"Ollama client initialized with {len(self.available_models)} models")
            return True
            
        except Exception as e:
            logging.error(f"Failed to initialize Ollama client: {e}")
            return False
    
    async def list_models(self) -> List[ModelInfo]:
        """Get list of available Ollama models."""
        if not self.client:
            raise ConnectionError("Client not initialized")
        
        try:
            response = await self.client.list()
            models = []
            
            # Handle the new Ollama client response format
            if hasattr(response, 'models'):
                model_list = response.models
            else:
                # Fallback for older format
                model_list = response.get('models', [])
            
            for model_data in model_list:
                # Handle both new object format and old dict format
                if hasattr(model_data, 'model'):
                    # New format: Model object
                    model_name = model_data.model
                    model_size = getattr(model_data, 'size', 0)
                else:
                    # Old format: dict
                    model_name = model_data.get('name', model_data.get('model', 'unknown'))
                    model_size = model_data.get('size', 0)
                
                # Ensure model_name is not None
                if not model_name:
                    model_name = 'unknown'
                
                model_info = ModelInfo(
                    name=str(model_name),
                    provider=ModelProvider.OLLAMA,
                    description=f"Local Ollama model: {model_name}",
                    size=self._format_size(model_size)
                )
                models.append(model_info)
            
            self.available_models = models
            return models
            
        except Exception as e:
            raise ConnectionError(f"Failed to list Ollama models: {e}")
    
    async def chat(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> ChatMessage:
        """Send chat messages and get response from Ollama."""
        if not self.client:
            raise ConnectionError("Client not initialized")
        
        model_name = model or self.current_model
        if not model_name:
            raise ModelNotFoundError("No model specified and no default model set")
        
        try:
            # Convert ChatMessage objects to Ollama format
            ollama_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            # Prepare generation options to clean up output
            # For reasoning models, we don't use stop sequences as they contain useful content
            options = {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "top_p": kwargs.get("top_p", 0.9),
                "top_k": kwargs.get("top_k", 40),
                "repeat_penalty": kwargs.get("repeat_penalty", 1.1),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            }
            
            # Only add stop sequences for non-reasoning models
            # Reasoning models (like deepseek-r1) need their thinking content for post-processing
            if not (model_name and ('r1' in model_name.lower() or 'reasoning' in model_name.lower())):
                options["stop"] = ["<think>", "</think>", "<thinking>", "</thinking>", "<reasoning>", "</reasoning>", "<thoughts>", "</thoughts>"]
            
            # Send request to Ollama
            response = await self.client.chat(
                model=model_name,
                messages=ollama_messages,
                options=options,
                **{k: v for k, v in kwargs.items() if k not in ["temperature", "top_p", "top_k", "repeat_penalty", "max_tokens"]}
            )
            
            # Extract and clean response content
            content = response['message']['content']
            
            # Post-process to remove any remaining thinking tags (if enabled in config)
            if self.config.clean_reasoning_tokens:
                content = self._clean_response_content(content)
            
            return ChatMessage(
                role="assistant",
                content=content,
                timestamp=datetime.now().isoformat(),
                model=model_name
            )
            
        except Exception as e:
            raise ChatClientError(f"Ollama chat failed: {e}")
    
    async def chat_stream(
        self, 
        messages: List[ChatMessage], 
        model: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Send chat messages and get streaming response from Ollama."""
        if not self.client:
            raise ConnectionError("Client not initialized")
        
        model_name = model or self.current_model
        if not model_name:
            raise ModelNotFoundError("No model specified and no default model set")
        
        try:
            # Convert ChatMessage objects to Ollama format
            ollama_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            # Prepare generation options (same as non-streaming)
            options = {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "top_p": kwargs.get("top_p", 0.9),
                "top_k": kwargs.get("top_k", 40),
                "repeat_penalty": kwargs.get("repeat_penalty", 1.1),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            }
            
            # Only add stop sequences for non-reasoning models
            if not (model_name and ('r1' in model_name.lower() or 'reasoning' in model_name.lower())):
                options["stop"] = ["<think>", "</think>", "<thinking>", "</thinking>", "<reasoning>", "</reasoning>", "<thoughts>", "</thoughts>"]
            
            # Send streaming request to Ollama
            stream = await self.client.chat(
                model=model_name,
                messages=ollama_messages,
                stream=True,
                options=options,
                **{k: v for k, v in kwargs.items() if k not in ["temperature", "top_p", "top_k", "repeat_penalty", "max_tokens"]}
            )
            
            # Track content for cleaning if needed
            full_content = ""
            
            async for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    chunk_content = chunk['message']['content']
                    full_content += chunk_content
                    
                    # For streaming, we need to be careful about partial tags
                    # Only clean if we have complete tags or at the end
                    if self.config.clean_reasoning_tokens:
                        # Check if chunk contains thinking tags
                        if any(tag in chunk_content.lower() for tag in ['<think', '</think', '<reasoning', '</reasoning']):
                            # Skip chunks that contain reasoning tags
                            continue
                    
                    yield chunk_content
                    
        except Exception as e:
            raise ChatClientError(f"Ollama streaming chat failed: {e}")
    
    async def health_check(self) -> bool:
        """Check if Ollama service is available and healthy."""
        try:
            if not self.client:
                return False
            
            # Try to list models as a health check
            await self.client.list()
            return True
            
        except Exception as e:
            logging.warning(f"Ollama health check failed: {e}")
            return False
    
    def _format_size(self, size_bytes: int) -> str:
        """Format model size in human-readable format."""
        if size_bytes == 0:
            return "Unknown"
        
        size = float(size_bytes)
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    async def pull_model(self, model_name: str) -> bool:
        """
        Pull/download a model from Ollama registry.
        
        Args:
            model_name: Name of the model to pull
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            raise ConnectionError("Client not initialized")
        
        try:
            logging.info(f"Pulling Ollama model: {model_name}")
            await self.client.pull(model_name)
            
            # Refresh available models list
            await self.list_models()
            logging.info(f"Successfully pulled model: {model_name}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to pull model {model_name}: {e}")
            return False
    
    async def delete_model(self, model_name: str) -> bool:
        """
        Delete a model from local storage.
        
        Args:
            model_name: Name of the model to delete
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            raise ConnectionError("Client not initialized")
        
        try:
            await self.client.delete(model_name)
            
            # Refresh available models list
            await self.list_models()
            
            # Update current model if it was deleted
            if self.current_model == model_name:
                self.current_model = self.available_models[0].name if self.available_models else None
            
            logging.info(f"Successfully deleted model: {model_name}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to delete model {model_name}: {e}")
            return False
    
    def _clean_response_content(self, content: str) -> str:
        """
        Clean response content by removing reasoning tokens and formatting.
        
        For reasoning models, this intelligently extracts the actual answer
        while preserving the main response content outside thinking tags.
        
        Args:
            content: Raw response content from the model
            
        Returns:
            Cleaned content without reasoning tokens but with main response preserved
        """
        import re
        
        original_content = content
        
        # Strategy 1: Extract content that's OUTSIDE thinking tags
        # This is the preferred approach as it gets the "public" response
        thinking_patterns = [
            r'<think>.*?</think>',
            r'<thinking>.*?</thinking>',
            r'<reasoning>.*?</reasoning>',
            r'<thoughts>.*?</thoughts>',
            r'<analysis>.*?</analysis>',
            r'<internal>.*?</internal>'
        ]
        
        # Remove thinking sections to get the main response
        cleaned_content = content
        for pattern in thinking_patterns:
            cleaned_content = re.sub(pattern, '', cleaned_content, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove any leftover opening/closing tags
        tag_patterns = [
            r'</?think>',
            r'</?thinking>',
            r'</?reasoning>',
            r'</?thoughts>',
            r'</?analysis>',
            r'</?internal>'
        ]
        
        for pattern in tag_patterns:
            cleaned_content = re.sub(pattern, '', cleaned_content, flags=re.IGNORECASE)
        
        # Clean up formatting and extra whitespace
        cleaned_content = re.sub(r'\n\s*\n', '\n\n', cleaned_content)
        cleaned_content = cleaned_content.strip()
        
        # If we have good content outside the thinking tags, use it
        if len(cleaned_content) > 20:
            return cleaned_content
        
        # Strategy 2: If no content outside thinking tags, extract from inside
        # This handles models that put everything in thinking tags
        extracted_content = ""
        for pattern in thinking_patterns:
            matches = re.findall(pattern, original_content, flags=re.DOTALL | re.IGNORECASE)
            if matches:
                # Look for the most substantial content in thinking tags
                for match in matches:
                    cleaned_match = match.strip()
                    if len(cleaned_match) > len(extracted_content):
                        extracted_content = cleaned_match
        
        # If we found substantial content in thinking tags, clean it up
        if len(extracted_content) > 20:
            # Try to extract a concise answer from the thinking content
            answer_patterns = [
                r'(?:therefore|so|thus|answer is|result is|equals?)[\s:]*([^.!\n]*[.!])',
                r'(?:final answer|conclusion)[\s:]*([^.!\n]*[.!])',
                r'([^.!]*\d+[^.!]*[.!])',  # Sentences with numbers (for math)
                r'([A-Z][^.!]*[.!])',      # Sentences starting with capital letters
            ]
            
            answer = ""
            for ans_pattern in answer_patterns:
                ans_matches = re.findall(ans_pattern, extracted_content, flags=re.IGNORECASE)
                if ans_matches:
                    potential_answer = ans_matches[-1].strip()
                    if len(potential_answer) > len(answer):
                        answer = potential_answer
            
            if answer:
                return answer
            else:
                # If no specific answer pattern found, return first substantial sentence
                sentences = re.split(r'[.!?]+', extracted_content)
                for sentence in sentences:
                    sentence = sentence.strip()
                    if len(sentence) > 10 and not sentence.lower().startswith(('i ', 'let', 'first', 'next')):
                        return sentence + '.'
        
        # Strategy 3: Fallback - clean the original content minimally
        fallback = original_content
        
        # Just remove the tag markers but keep content
        fallback = re.sub(r'</?(?:think|thinking|reasoning|thoughts|analysis|internal)>', '', fallback, flags=re.IGNORECASE)
        
        # Clean up excessive formatting
        fallback = re.sub(r'\*\*(.*?)\*\*', r'\1', fallback)  # Bold
        fallback = re.sub(r'#{1,6}\s*(.*)', r'\1', fallback)  # Headers
        fallback = re.sub(r'\\[\[\]{}()]', '', fallback)      # Escape chars
        fallback = re.sub(r'\n\s*\n', '\n\n', fallback)
        fallback = fallback.strip()
        
        return fallback if len(fallback) > len(cleaned_content) else cleaned_content
    
    async def close(self) -> None:
        """Close the client and cleanup resources."""
        # Ollama client doesn't need explicit cleanup, but we'll reset our state
        self.client = None
        self.available_models = []
        self.current_model = None
        logging.info("Ollama client closed")
