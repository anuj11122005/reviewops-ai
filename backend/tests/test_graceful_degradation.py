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
