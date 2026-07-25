"""Hugging Face provider for the Model Gateway."""

import logging
from typing import cast

from huggingface_hub import AsyncInferenceClient
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)


class HuggingFaceProviderError(Exception):
    """Raised when Hugging Face API calls fail."""

    pass


class HuggingFaceProvider:
    """Client for Hugging Face Inference API.

    Maintains separate AsyncInferenceClient instances per provider, since
    each provider is a distinct backend (Together, Novita, etc.) with its
    own model catalog and quota.
    """

    def __init__(self, token: str | None = None) -> None:
        self._token = token
        # Default client for embeddings (hf-inference provider handles feature-extraction)
        self.client = AsyncInferenceClient(token=token)
        # Cache of provider -> AsyncInferenceClient so we don't re-create per call
        self._chat_clients: dict[str, AsyncInferenceClient] = {}

    def _get_chat_client(self, provider: str) -> AsyncInferenceClient:
        """Get or create an AsyncInferenceClient pinned to the given provider."""
        if provider not in self._chat_clients:
            self._chat_clients[provider] = AsyncInferenceClient(
                token=self._token, provider=provider
            )
        return self._chat_clients[provider]

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def get_embeddings(self, texts: list[str], model: str) -> list[list[float]]:
        """Get embeddings for a list of texts."""
        try:
            import numpy as np

            response = await self.client.feature_extraction(texts, model=model)
            if isinstance(response, np.ndarray):
                return cast(list[list[float]], response.tolist())
            if not isinstance(response, list):
                raise HuggingFaceProviderError(
                    f"Unexpected response type: {type(response)}"
                )
            return cast(list[list[float]], response)
        except Exception as e:
            raise HuggingFaceProviderError(f"Failed to get embeddings: {e}") from e

    @retry(
        stop=stop_after_attempt(2),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def generate_text(
        self, prompt: str, model: str, provider: str = "together"
    ) -> str:
        """Generate text from a Hugging Face model via the specified provider.

        Args:
            prompt: The user prompt to send.
            model: HuggingFace model ID (e.g. 'Qwen/Qwen2.5-7B-Instruct').
            provider: Inference provider to route through (e.g. 'together',
                      'novita', 'fireworks-ai'). Each provider has its own
                      model catalog and free-tier quota.
        """
        try:
            client = self._get_chat_client(provider)
            messages = [{"role": "user", "content": prompt}]
            response = await client.chat_completion(
                messages=messages,
                model=model,
                max_tokens=512,
            )
            return str(response.choices[0].message.content).strip()
        except Exception as e:
            raise HuggingFaceProviderError(
                f"Failed to generate text ({provider}/{model}): {e}"
            ) from e
