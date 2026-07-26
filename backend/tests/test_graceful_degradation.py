from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
import requests

from app.agents.deployment_agent import DeploymentAgent
from app.agents.embedding_agent import EmbeddingAgent
from app.model_gateway.gateway import ModelGateway


@pytest.mark.asyncio
async def test_embedding_agent_graceful_degradation(caplog):
    # Mock gateway
    gateway = AsyncMock(spec=ModelGateway)
    agent = EmbeddingAgent(gateway=gateway)

    state = {
        "pull_number": 123,
        "valid_files": [{"filename": "test.py", "content": "print('hello')"}],
    }

    # Mock _ensure_collection to raise RequestError
    with patch.object(
        agent,
        "_ensure_collection",
        side_effect=httpx.RequestError("Connection refused", request=MagicMock()),
    ):
        result = await agent.execute(state)

        # Should return empty dict and not raise AgentExecutionError
        assert result == {}
        assert "Qdrant connection failed for PR 123" in caplog.text


@pytest.mark.asyncio
async def test_deployment_agent_graceful_degradation(caplog):
    agent = DeploymentAgent(tracking_uri="http://fake-mlflow:5000")
    state = {"pr_id": 123}

    # Mock the mlflow client to raise a requests.exceptions.ConnectionError
    with patch.object(
        agent.client,
        "search_model_versions",
        side_effect=requests.exceptions.ConnectionError("Connection refused"),
    ):
        result = await agent.execute(state)

        # Should return Manual Review status and not raise AgentExecutionError
        assert result == {
            "deployment_status": "MLflow unreachable - Manual Review Required."
        }
        assert "MLflow connection failed" in caplog.text


@pytest.mark.asyncio
async def test_model_gateway_text_generation_fallback_success(caplog):
    gateway = ModelGateway(hf_token="fake")

    # Mock cache to always miss
    gateway.cache.get = AsyncMock(return_value=None)
    gateway.cache.set = AsyncMock()

    # Create an AsyncMock for generate_text that fails on the first call, succeeds on the second
    mock_generate = AsyncMock(
        side_effect=[Exception("Primary model failed"), "Fallback success string"]
    )
    gateway.hf_provider.generate_text = mock_generate

    # Execute without passing a model, so it uses the default list
    # Primary: together/Qwen/Qwen2.5-7B-Instruct
    # Fallback: novita/meta-llama/Meta-Llama-3.1-8B-Instruct
    result = await gateway.generate_text("Test prompt")

    # Verify the fallback succeeded and returned the mocked string
    assert result == "Fallback success string"
    assert mock_generate.call_count == 2

    # Verify the primary model was called and failed
    mock_generate.assert_any_call(
        "Test prompt", model="Qwen/Qwen2.5-7B-Instruct", provider="together"
    )

    # Verify the fallback loop correctly moved to the second model in the list
    mock_generate.assert_any_call(
        "Test prompt", model="meta-llama/Meta-Llama-3.1-8B-Instruct", provider="novita"
    )

    assert (
        "Failed to generate text from together/Qwen/Qwen2.5-7B-Instruct: Primary model failed. Trying fallback..."
        in caplog.text
    )
