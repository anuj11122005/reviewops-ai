"""Model Gateway for routing, caching, and fallback."""

import hashlib
import logging
from typing import Any

from app.model_gateway.cache import ModelCache
from app.model_gateway.providers.huggingface import HuggingFaceProvider

logger = logging.getLogger(__name__)


class ModelGatewayError(Exception):
    """Raised when the gateway cannot fulfill a request."""

    pass


# Each entry is (provider, model). The gateway tries them in order.
# If the primary (together/Qwen2.5) fails (quota, outage), we fall
# through to the same model on novita, then to Llama-3.3-70B on
# together (higher-quality but heavier on quota), then Llama-3.1-8B
# on novita as a final safety net.
DEFAULT_TEXT_MODELS: list[tuple[str, str]] = [
    ("together", "Qwen/Qwen2.5-7B-Instruct"),
    ("novita", "meta-llama/Llama-3.1-8B-Instruct"),
    ("together", "meta-llama/Llama-3.3-70B-Instruct"),
    ("fireworks-ai", "meta-llama/Llama-3.1-8B-Instruct"),
]


class ModelGateway:
    """Central choke point for all AI model calls."""

    def __init__(self, hf_token: str | None = None) -> None:
        self.cache = ModelCache()
        self.hf_provider = HuggingFaceProvider(token=hf_token)
        # Default model for embeddings
        self.default_embedding_models = [
            "sentence-transformers/all-MiniLM-L6-v2",
            "BAAI/bge-small-en-v1.5",
        ]

    def _generate_cache_key(self, prefix: str, data: Any) -> str:
        """Generate a consistent cache key."""
        hashed = hashlib.sha256(str(data).encode()).hexdigest()
        return f"{prefix}:{hashed}"

    async def get_embeddings(self, texts: list[str]) -> list[list[float]] | None:
        """Get embeddings, using cache and fallback logic."""
        if not texts:
            return []

        cache_key = self._generate_cache_key("embed", texts)
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug("Embeddings found in cache.")
            from typing import cast

            return cast(list[list[float]], cached)

        for model in self.default_embedding_models:
            logger.info(f"Fetching embeddings from HF model {model}")
            try:
                embeddings = await self.hf_provider.get_embeddings(texts, model)
                await self.cache.set(cache_key, embeddings)
                return embeddings
            except Exception as e:
                logger.warning(
                    f"Failed to get embeddings from {model}: {e}. Trying fallback..."
                )

        logger.error("All embedding models failed.")
        return None

    async def generate_text(self, prompt: str, model: str | None = None) -> str | None:
        """Generate text, using cache and multi-provider fallback logic.

        Tries each (provider, model) pair in DEFAULT_TEXT_MODELS in order.
        If a caller passes a specific model, it is prepended (on the default
        'together' provider) so it gets first priority.
        """
        if not prompt:
            return None

        fallback_chain = list(DEFAULT_TEXT_MODELS)
        if model and model != "HuggingFaceH4/zephyr-7b-beta":
            # Prepend caller-specified model on the default provider
            fallback_chain = [("together", model)] + fallback_chain

        for provider, m in fallback_chain:
            cache_key = self._generate_cache_key("text_gen", f"{provider}:{m}:{prompt}")
            cached = await self.cache.get(cache_key)
            if cached:
                logger.debug("Generated text found in cache.")
                return str(cached)

            logger.info(f"Generating text from {provider}/{m}")
            try:
                text = await self.hf_provider.generate_text(prompt, m, provider)
                await self.cache.set(cache_key, text)
                return text
            except Exception as e:
                logger.warning(
                    f"Failed to generate text from {provider}/{m}: {e}. "
                    f"Trying next fallback..."
                )

        logger.error("All text generation models/providers failed.")
        return None
