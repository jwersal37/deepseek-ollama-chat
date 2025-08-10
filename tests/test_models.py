"""
Comprehensive tests for model client system
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

from models.base_client import (
    BaseChatClient, ChatMessage, ModelInfo, ModelProvider,
    ChatClientError, ConnectionError, AuthenticationError, ModelNotFoundError
)
from models.deepseek_client import DeepSeekClient
from models.ollama_client import OllamaClient
from models.model_manager import ModelManager


class TestChatMessage:
    """Test ChatMessage data structure."""
    
    def test_chat_message_creation(self):
        """Test creating a ChatMessage."""
        msg = ChatMessage(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.timestamp is None
        assert msg.model is None
    
    def test_chat_message_with_all_fields(self):
        """Test ChatMessage with all fields."""
        timestamp = datetime.now().isoformat()
        msg = ChatMessage(
            role="assistant",
            content="Hi there!",
            timestamp=timestamp,
            model="test-model"
        )
        assert msg.role == "assistant"
        assert msg.content == "Hi there!"
        assert msg.timestamp == timestamp
        assert msg.model == "test-model"
    
    def test_chat_message_to_dict(self):
        """Test converting ChatMessage to dictionary."""
        msg = ChatMessage(role="user", content="Test")
        dict_result = msg.to_dict()
        
        assert dict_result["role"] == "user"
        assert dict_result["content"] == "Test"
        assert "timestamp" not in dict_result
        assert "model" not in dict_result
    
    def test_chat_message_to_dict_complete(self):
        """Test converting complete ChatMessage to dictionary."""
        timestamp = "2023-01-01T12:00:00"
        msg = ChatMessage(
            role="assistant",
            content="Response",
            timestamp=timestamp,
            model="gpt-3.5"
        )
        dict_result = msg.to_dict()
        
        assert dict_result["role"] == "assistant"
        assert dict_result["content"] == "Response"
        assert dict_result["timestamp"] == timestamp
        assert dict_result["model"] == "gpt-3.5"


class TestModelInfo:
    """Test ModelInfo data structure."""
    
    def test_model_info_creation(self):
        """Test creating ModelInfo."""
        model = ModelInfo(name="test-model", provider=ModelProvider.OLLAMA)
        assert model.name == "test-model"
        assert model.provider == ModelProvider.OLLAMA
        assert model.description is None
        assert model.size is None
        assert model.context_length is None
    
    def test_model_info_complete(self):
        """Test ModelInfo with all fields."""
        model = ModelInfo(
            name="llama2",
            provider=ModelProvider.OLLAMA,
            description="Large language model",
            size="7B",
            context_length=4096
        )
        assert model.name == "llama2"
        assert model.provider == ModelProvider.OLLAMA
        assert model.description == "Large language model"
        assert model.size == "7B"
        assert model.context_length == 4096


class TestBaseChatClient:
    """Test base chat client functionality."""
    
    class MockChatClient(BaseChatClient):
        """Mock implementation for testing."""
        
        def __init__(self):
            super().__init__(ModelProvider.OLLAMA)
            self.initialized = False
        
        async def initialize(self):
            self.initialized = True
            return True
        
        async def list_models(self):
            return [
                ModelInfo("model1", ModelProvider.OLLAMA),
                ModelInfo("model2", ModelProvider.OLLAMA)
            ]
        
        async def chat(self, messages, model=None, **kwargs):
            return ChatMessage("assistant", "Mock response", model=model)
        
        async def chat_stream(self, messages, model=None, **kwargs):
            for chunk in ["Hello", " ", "world", "!"]:
                yield chunk
        
        async def health_check(self):
            return self.initialized
    
    def test_base_client_initialization(self):
        """Test base client initialization."""
        client = self.MockChatClient()
        assert client.provider == ModelProvider.OLLAMA
        assert client.available_models == []
        assert client.current_model is None
    
    @pytest.mark.asyncio
    async def test_base_client_initialization_async(self):
        """Test async initialization."""
        client = self.MockChatClient()
        result = await client.initialize()
        assert result is True
        assert client.initialized is True
    
    @pytest.mark.asyncio
    async def test_list_models(self):
        """Test listing models."""
        client = self.MockChatClient()
        await client.initialize()
        models = await client.list_models()
        
        assert len(models) == 2
        assert models[0].name == "model1"
        assert models[1].name == "model2"
    
    def test_set_model_success(self):
        """Test setting a valid model."""
        client = self.MockChatClient()
        client.available_models = [
            ModelInfo("model1", ModelProvider.OLLAMA),
            ModelInfo("model2", ModelProvider.OLLAMA)
        ]
        
        result = client.set_model("model1")
        assert result is True
        assert client.current_model == "model1"
    
    def test_set_model_invalid(self):
        """Test setting an invalid model."""
        client = self.MockChatClient()
        client.available_models = [
            ModelInfo("model1", ModelProvider.OLLAMA)
        ]
        
        result = client.set_model("nonexistent")
        assert result is False
        assert client.current_model is None
    
    def test_get_provider_name(self):
        """Test getting provider name."""
        client = self.MockChatClient()
        assert client.get_provider_name() == "ollama"


class TestDeepSeekClient:
    """Test DeepSeek client implementation."""
    
    @pytest.mark.asyncio
    async def test_deepseek_initialization_no_api_key(self):
        """Test DeepSeek initialization without API key."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = None
            
            client = DeepSeekClient()
            result = await client.initialize()
            assert result is False
    
    @pytest.mark.asyncio
    async def test_deepseek_initialization_with_api_key(self):
        """Test DeepSeek initialization with API key."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.deepseek_base_url = "https://api.deepseek.com"
            mock_config.return_value.app_name = "Test App"
            mock_config.return_value.app_version = "1.0.0"
            mock_config.return_value.request_timeout = 30
            
            client = DeepSeekClient()
            
            # Mock the health check to return True
            with patch.object(client, 'health_check', return_value=True):
                result = await client.initialize()
                assert result is True
                assert client.session is not None
                assert client.current_model == "deepseek-chat"
    
    def test_deepseek_list_models(self):
        """Test DeepSeek model listing."""
        client = DeepSeekClient()
        models = client.known_models
        
        assert len(models) >= 2
        assert any(model.name == "deepseek-chat" for model in models)
        assert any(model.name == "deepseek-coder" for model in models)
        assert all(model.provider == ModelProvider.DEEPSEEK for model in models)
    
    @pytest.mark.asyncio
    async def test_deepseek_chat_no_session(self):
        """Test chat without initialized session."""
        client = DeepSeekClient()
        messages = [ChatMessage("user", "Hello")]
        
        with pytest.raises(ConnectionError, match="Client not initialized"):
            await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_deepseek_chat_no_model(self):
        """Test chat without model specified."""
        client = DeepSeekClient()
        client.session = Mock()  # Mock session
        messages = [ChatMessage("user", "Hello")]
        
        with pytest.raises(ModelNotFoundError, match="No model specified"):
            await client.chat(messages)


class TestOllamaClient:
    """Test Ollama client implementation."""
    
    @pytest.mark.asyncio
    async def test_ollama_initialization_success(self):
        """Test successful Ollama initialization."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.ollama_host = "http://localhost:11434"
            mock_config.return_value.ollama_default_model = "llama2"
            
            client = OllamaClient()
            
            # Mock the AsyncClient and list_models
            mock_client = AsyncMock()
            mock_client.list.return_value = {
                'models': [
                    {'name': 'llama2', 'size': 3800000000},
                    {'name': 'codellama', 'size': 7000000000}
                ]
            }
            
            with patch('ollama.AsyncClient', return_value=mock_client):
                result = await client.initialize()
                assert result is True
                assert client.current_model == "llama2"
                assert len(client.available_models) == 2
    
    @pytest.mark.asyncio
    async def test_ollama_initialization_failure(self):
        """Test failed Ollama initialization."""
        with patch('config.settings.get_config') as mock_config:
            mock_config.return_value.ollama_host = "http://localhost:11434"
            
            client = OllamaClient()
            
            # Mock the AsyncClient to raise an exception
            with patch('ollama.AsyncClient', side_effect=Exception("Connection failed")):
                result = await client.initialize()
                assert result is False
    
    def test_ollama_format_size(self):
        """Test size formatting utility."""
        client = OllamaClient()
        
        assert client._format_size(0) == "Unknown"
        assert client._format_size(1024) == "1.0 KB"
        assert client._format_size(1024 * 1024) == "1.0 MB"
        assert client._format_size(1024 * 1024 * 1024) == "1.0 GB"
        assert client._format_size(1024 * 1024 * 1024 * 1024) == "1.0 TB"
    
    @pytest.mark.asyncio
    async def test_ollama_chat_no_client(self):
        """Test chat without initialized client."""
        client = OllamaClient()
        messages = [ChatMessage("user", "Hello")]
        
        with pytest.raises(ConnectionError, match="Client not initialized"):
            await client.chat(messages)
    
    @pytest.mark.asyncio
    async def test_ollama_pull_model(self):
        """Test pulling a model."""
        client = OllamaClient()
        mock_client = AsyncMock()
        client.client = mock_client
        
        # Mock the list method for refresh
        mock_client.list.return_value = {'models': []}
        
        result = await client.pull_model("llama2")
        assert result is True
        mock_client.pull.assert_called_once_with("llama2")


class TestModelManager:
    """Test model manager functionality."""
    
    @pytest.mark.asyncio
    async def test_model_manager_initialization(self):
        """Test model manager initialization."""
        manager = ModelManager()
        
        # Mock both clients to succeed
        with patch('models.model_manager.DeepSeekClient') as mock_deepseek, \
             patch('models.model_manager.OllamaClient') as mock_ollama, \
             patch('config.settings.get_config') as mock_config:
            
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.default_provider = "ollama"
            
            # Mock client instances
            mock_deepseek_instance = AsyncMock()
            mock_deepseek_instance.initialize.return_value = True
            mock_deepseek.return_value = mock_deepseek_instance
            
            mock_ollama_instance = AsyncMock()
            mock_ollama_instance.initialize.return_value = True
            mock_ollama.return_value = mock_ollama_instance
            
            results = await manager.initialize()
            
            assert results[ModelProvider.DEEPSEEK] is True
            assert results[ModelProvider.OLLAMA] is True
            assert len(manager.clients) == 2
    
    @pytest.mark.asyncio
    async def test_model_manager_switch_provider(self):
        """Test switching providers."""
        manager = ModelManager()
        
        # Add mock clients
        mock_client = Mock()
        manager.clients[ModelProvider.OLLAMA] = mock_client
        
        result = await manager.switch_provider(ModelProvider.OLLAMA)
        assert result is True
        assert manager.active_client == mock_client
        assert manager.active_provider == ModelProvider.OLLAMA
    
    @pytest.mark.asyncio
    async def test_model_manager_switch_unavailable_provider(self):
        """Test switching to unavailable provider."""
        manager = ModelManager()
        
        result = await manager.switch_provider(ModelProvider.DEEPSEEK)
        assert result is False
        assert manager.active_client is None
    
    def test_model_manager_get_status(self):
        """Test getting manager status."""
        manager = ModelManager()
        
        # Add mock client
        mock_client = Mock()
        mock_client.get_current_model.return_value = "test-model"
        manager.clients[ModelProvider.OLLAMA] = mock_client
        manager.active_client = mock_client
        manager.active_provider = ModelProvider.OLLAMA
        
        status = manager.get_status()
        
        assert status["active_provider"] == "ollama"
        assert status["active_model"] == "test-model"
        assert status["total_clients"] == 1
        assert ModelProvider.OLLAMA.value in status["available_providers"]


@pytest.mark.integration
class TestModelIntegration:
    """Integration tests for the entire model system."""
    
    @pytest.mark.asyncio
    async def test_end_to_end_model_flow(self):
        """Test complete model system flow."""
        manager = ModelManager()
        
        # Mock successful initialization
        with patch('models.model_manager.DeepSeekClient') as mock_deepseek, \
             patch('models.model_manager.OllamaClient') as mock_ollama, \
             patch('config.settings.get_config') as mock_config:
            
            mock_config.return_value.deepseek_api_key = "test-key"
            mock_config.return_value.default_provider = "ollama"
            
            # Setup mock clients
            mock_deepseek_instance = AsyncMock()
            mock_deepseek_instance.initialize.return_value = True
            mock_deepseek_instance.list_models.return_value = [
                ModelInfo("deepseek-chat", ModelProvider.DEEPSEEK)
            ]
            mock_deepseek_instance.health_check.return_value = True
            mock_deepseek.return_value = mock_deepseek_instance
            
            mock_ollama_instance = AsyncMock()
            mock_ollama_instance.initialize.return_value = True
            mock_ollama_instance.list_models.return_value = [
                ModelInfo("llama2", ModelProvider.OLLAMA)
            ]
            mock_ollama_instance.health_check.return_value = True
            mock_ollama.return_value = mock_ollama_instance
            
            # Test initialization
            init_results = await manager.initialize()
            assert all(init_results.values())
            
            # Test getting models
            all_models = await manager.get_all_models()
            assert len(all_models) == 2
            assert ModelProvider.DEEPSEEK in all_models
            assert ModelProvider.OLLAMA in all_models
            
            # Test health checks
            health_results = await manager.health_check_all()
            assert all(health_results.values())
            
            # Test switching providers
            switch_result = await manager.switch_provider(ModelProvider.DEEPSEEK)
            assert switch_result is True
            
            # Test status
            status = manager.get_status()
            assert status["active_provider"] == "deepseek"
            
            # Cleanup
            await manager.close()


@pytest.mark.slow
class TestModelPerformance:
    """Performance tests for model system."""
    
    @pytest.mark.asyncio
    async def test_concurrent_model_operations(self):
        """Test concurrent model operations."""
        manager = ModelManager()
        
        # Mock a client
        mock_client = AsyncMock()
        mock_client.health_check.return_value = True
        manager.clients[ModelProvider.OLLAMA] = mock_client
        manager.active_client = mock_client
        
        # Run multiple health checks concurrently
        tasks = [manager.health_check_active() for _ in range(10)]
        results = await asyncio.gather(*tasks)
        
        assert all(results)
        assert mock_client.health_check.call_count == 10
