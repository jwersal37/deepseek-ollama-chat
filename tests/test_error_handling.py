"""
Comprehensive error handling and edge case tests
"""

import pytest
import asyncio
import aiohttp
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from unittest.mock import call

from models.base_client import (
    ChatClientError, ConnectionError, AuthenticationError, 
    ModelNotFoundError, RateLimitError
)
from models.deepseek_client import DeepSeekClient
from models.ollama_client import OllamaClient
from models.model_manager import ModelManager


class TestErrorHandling:
    """Test comprehensive error handling."""
    
    @pytest.mark.asyncio
    async def test_deepseek_authentication_error(self):
        """Test DeepSeek authentication error handling."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = "invalid-key"
            mock_config.return_value.deepseek_base_url = "https://api.deepseek.com"
            mock_config.return_value.app_name = "Test"
            mock_config.return_value.app_version = "1.0"
            mock_config.return_value.request_timeout = 30
            mock_config.return_value.max_tokens = 4096
            
            client = DeepSeekClient()
            
            # Mock session with 401 response
            mock_response = AsyncMock()
            mock_response.status = 401
            mock_response.text.return_value = "Unauthorized"
            
            mock_session = AsyncMock()
            mock_session.post.return_value.__aenter__.return_value = mock_response
            client.session = mock_session
            
            messages = [{"role": "user", "content": "test"}]
            
            with pytest.raises(AuthenticationError):
                await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_deepseek_rate_limit_error(self):
        """Test DeepSeek rate limit error handling."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.deepseek_base_url = "https://api.deepseek.com"
            mock_config.return_value.app_name = "Test"
            mock_config.return_value.app_version = "1.0"
            mock_config.return_value.request_timeout = 30
            mock_config.return_value.max_tokens = 4096
            
            client = DeepSeekClient()
            
            # Mock session with 429 response
            mock_response = AsyncMock()
            mock_response.status = 429
            mock_response.text.return_value = "Rate limit exceeded"
            
            mock_session = AsyncMock()
            mock_session.post.return_value.__aenter__.return_value = mock_response
            client.session = mock_session
            
            messages = [{"role": "user", "content": "test"}]
            
            with pytest.raises(RateLimitError):
                await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_deepseek_network_error(self):
        """Test DeepSeek network error handling."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.deepseek_base_url = "https://api.deepseek.com"
            mock_config.return_value.app_name = "Test"
            mock_config.return_value.app_version = "1.0"
            mock_config.return_value.request_timeout = 30
            mock_config.return_value.max_tokens = 4096
            
            client = DeepSeekClient()
            
            # Mock session to raise network error
            mock_session = AsyncMock()
            mock_session.post.side_effect = aiohttp.ClientError("Network error")
            client.session = mock_session
            
            messages = [{"role": "user", "content": "test"}]
            
            with pytest.raises(ConnectionError):
                await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_ollama_connection_error(self):
        """Test Ollama connection error handling."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.ollama_host = "http://localhost:11434"
            
            client = OllamaClient()
            
            # Mock client to raise exception
            mock_ollama_client = AsyncMock()
            mock_ollama_client.chat.side_effect = Exception("Connection refused")
            client.client = mock_ollama_client
            client.current_model = "test-model"
            
            messages = [{"role": "user", "content": "test"}]
            
            with pytest.raises(ChatClientError):
                await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_model_manager_initialization_partial_failure(self):
        """Test model manager with partial client failures."""
        manager = ModelManager()
        
        with patch('models.model_manager.DeepSeekClient') as mock_deepseek, \
             patch('models.model_manager.OllamaClient') as mock_ollama, \
             patch('config.settings.get_config') as mock_config:
            
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.default_provider = "ollama"
            
            # DeepSeek succeeds
            mock_deepseek_instance = AsyncMock()
            mock_deepseek_instance.initialize.return_value = True
            mock_deepseek.return_value = mock_deepseek_instance
            
            # Ollama fails
            mock_ollama_instance = AsyncMock()
            mock_ollama_instance.initialize.return_value = False
            mock_ollama.return_value = mock_ollama_instance
            
            results = await manager.initialize()
            
            assert results[mock_deepseek_instance.provider] is True
            assert results[mock_ollama_instance.provider] is False
            assert len(manager.clients) == 1  # Only DeepSeek should be added
    
    @pytest.mark.asyncio
    async def test_model_manager_chat_no_active_client(self):
        """Test model manager chat with no active client."""
        manager = ModelManager()
        messages = [{"role": "user", "content": "test"}]
        
        with pytest.raises(RuntimeError, match="No active client available"):
            await manager.chat(messages)


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_chat_message_empty_content(self):
        """Test ChatMessage with empty content."""
        from models.base_client import ChatMessage
        
        msg = ChatMessage(role="user", content="")
        assert msg.content == ""
        assert msg.to_dict()["content"] == ""
    
    def test_chat_message_very_long_content(self):
        """Test ChatMessage with very long content."""
        from models.base_client import ChatMessage
        
        long_content = "x" * 100000  # 100K characters
        msg = ChatMessage(role="user", content=long_content)
        assert len(msg.content) == 100000
        assert msg.to_dict()["content"] == long_content
    
    def test_model_info_special_characters(self):
        """Test ModelInfo with special characters."""
        from models.base_client import ModelInfo, ModelProvider
        
        model = ModelInfo(
            name="model-with-special-chars-!@#$%",
            provider=ModelProvider.OLLAMA,
            description="Description with émojis 🚀 and ünïcödé"
        )
        assert "!@#$%" in model.name
        assert "🚀" in model.description
        assert "ünïcödé" in model.description
    
    @pytest.mark.asyncio
    async def test_deepseek_malformed_response(self):
        """Test DeepSeek with malformed API response."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.deepseek_base_url = "https://api.deepseek.com"
            mock_config.return_value.app_name = "Test"
            mock_config.return_value.app_version = "1.0"
            mock_config.return_value.request_timeout = 30
            mock_config.return_value.max_tokens = 4096
            
            client = DeepSeekClient()
            
            # Mock session with malformed response
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json.return_value = {"invalid": "response"}  # Missing 'choices'
            
            mock_session = AsyncMock()
            mock_session.post.return_value.__aenter__.return_value = mock_response
            client.session = mock_session
            
            messages = [{"role": "user", "content": "test"}]
            
            with pytest.raises(ChatClientError, match="No response choices"):
                await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_ollama_model_size_edge_cases(self):
        """Test Ollama model size formatting edge cases."""
        client = OllamaClient()
        
        # Test various size values
        assert client._format_size(0) == "Unknown"
        assert client._format_size(1) == "1.0 B"
        assert client._format_size(1023) == "1023.0 B"
        assert client._format_size(1024) == "1.0 KB"
        assert client._format_size(1536) == "1.5 KB"  # 1.5 KB
        
        # Test very large sizes
        huge_size = 1024 ** 5  # Petabytes
        result = client._format_size(huge_size)
        assert "PB" in result
    
    @pytest.mark.asyncio
    async def test_model_manager_health_check_mixed_results(self):
        """Test model manager health check with mixed results."""
        manager = ModelManager()
        
        # Add mock clients with different health statuses
        healthy_client = AsyncMock()
        healthy_client.health_check.return_value = True
        
        unhealthy_client = AsyncMock()
        unhealthy_client.health_check.return_value = False
        
        manager.clients = {
            ModelProvider.DEEPSEEK: healthy_client,
            ModelProvider.OLLAMA: unhealthy_client
        }
        
        results = await manager.health_check_all()
        
        assert results[ModelProvider.DEEPSEEK] is True
        assert results[ModelProvider.OLLAMA] is False
    
    @pytest.mark.asyncio
    async def test_model_manager_health_check_exception(self):
        """Test model manager health check with client exception."""
        manager = ModelManager()
        
        # Add mock client that raises exception
        failing_client = AsyncMock()
        failing_client.health_check.side_effect = Exception("Health check failed")
        
        manager.clients = {ModelProvider.OLLAMA: failing_client}
        
        results = await manager.health_check_all()
        
        assert results[ModelProvider.OLLAMA] is False


class TestConcurrency:
    """Test concurrent operations and thread safety."""
    
    @pytest.mark.asyncio
    async def test_concurrent_health_checks(self):
        """Test concurrent health checks."""
        manager = ModelManager()
        
        # Add mock clients
        mock_clients = {}
        for provider in [ModelProvider.DEEPSEEK, ModelProvider.OLLAMA]:
            client = AsyncMock()
            client.health_check = AsyncMock(return_value=True)
            mock_clients[provider] = client
        
        manager.clients = mock_clients
        
        # Run multiple health checks concurrently
        tasks = [manager.health_check_all() for _ in range(5)]
        results = await asyncio.gather(*tasks)
        
        # All should succeed
        for result in results:
            assert all(result.values())
        
        # Each client should have been called 5 times
        for client in mock_clients.values():
            assert client.health_check.call_count == 5
    
    @pytest.mark.asyncio
    async def test_concurrent_model_switching(self):
        """Test concurrent model switching."""
        manager = ModelManager()
        
        # Add mock clients
        for provider in [ModelProvider.DEEPSEEK, ModelProvider.OLLAMA]:
            mock_client = Mock()
            manager.clients[provider] = mock_client
        
        # Try to switch providers concurrently
        tasks = [
            manager.switch_provider(ModelProvider.DEEPSEEK),
            manager.switch_provider(ModelProvider.OLLAMA),
            manager.switch_provider(ModelProvider.DEEPSEEK),
        ]
        
        results = await asyncio.gather(*tasks)
        
        # All should succeed
        assert all(results)
        # Final state should be consistent
        assert manager.active_provider in [ModelProvider.DEEPSEEK, ModelProvider.OLLAMA]


class TestMemoryManagement:
    """Test memory management and cleanup."""
    
    @pytest.mark.asyncio
    async def test_model_manager_cleanup(self):
        """Test proper cleanup of model manager."""
        manager = ModelManager()
        
        # Add mock clients with close methods
        mock_clients = {}
        for provider in [ModelProvider.DEEPSEEK, ModelProvider.OLLAMA]:
            client = Mock()
            client.close = AsyncMock()
            mock_clients[provider] = client
        
        manager.clients = mock_clients
        manager.active_client = mock_clients[ModelProvider.DEEPSEEK]
        manager.active_provider = ModelProvider.DEEPSEEK
        
        # Test cleanup
        await manager.close()
        
        # Verify cleanup
        assert len(manager.clients) == 0
        assert manager.active_client is None
        assert manager.active_provider is None
        
        # Verify close was called on all clients
        for client in mock_clients.values():
            client.close.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_deepseek_client_cleanup(self):
        """Test DeepSeek client cleanup."""
        client = DeepSeekClient()
        
        # Mock session
        mock_session = AsyncMock()
        client.session = mock_session
        
        # Test cleanup
        await client.close()
        
        # Verify session was closed
        mock_session.close.assert_called_once()
        assert client.session is None


@pytest.mark.slow
class TestStressTests:
    """Stress tests for the model system."""
    
    @pytest.mark.asyncio
    async def test_rapid_provider_switching(self):
        """Test rapid provider switching."""
        manager = ModelManager()
        
        # Add mock clients
        for provider in [ModelProvider.DEEPSEEK, ModelProvider.OLLAMA]:
            mock_client = Mock()
            manager.clients[provider] = mock_client
        
        # Rapidly switch providers
        for i in range(100):
            provider = ModelProvider.DEEPSEEK if i % 2 == 0 else ModelProvider.OLLAMA
            result = await manager.switch_provider(provider)
            assert result is True
            assert manager.active_provider == provider
    
    @pytest.mark.asyncio
    async def test_many_concurrent_operations(self):
        """Test many concurrent operations."""
        manager = ModelManager()
        
        # Add mock client
        mock_client = AsyncMock()
        mock_client.health_check.return_value = True
        manager.clients[ModelProvider.OLLAMA] = mock_client
        manager.active_client = mock_client
        
        # Run many concurrent health checks
        tasks = [manager.health_check_active() for _ in range(100)]
        results = await asyncio.gather(*tasks)
        
        # All should succeed
        assert all(results)
        assert mock_client.health_check.call_count == 100
