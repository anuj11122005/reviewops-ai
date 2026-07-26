import asyncio
import logging
import os

from dotenv import load_dotenv
from huggingface_hub import AsyncInferenceClient

from app.model_gateway.gateway import ModelGateway

# Load env to ensure HF token is present
load_dotenv()

logging.basicConfig(level=logging.INFO)


async def test_live_fallback():
    gateway = ModelGateway(hf_token=os.getenv("HF_TOKEN"))

    # Monkeypatch to spy on the exact client that fires the successful request
    original_chat_completion = AsyncInferenceClient.chat_completion

    async def spy_chat_completion(self, *args, **kwargs):
        provider = getattr(self, "provider", "Unknown (Check self.headers)")
        headers = getattr(self, "headers", {})
        print("\n" + "=" * 60)
        print("--- ACTUAL API REQUEST INTERCEPTED ---")
        print(f"Client Provider attribute: {provider}")
        print(
            f"Client headers: { {k:v for k,v in headers.items() if 'token' not in k.lower() and 'auth' not in k.lower()} }"
        )
        print(f"Model argument: {kwargs.get('model')}")
        print("=" * 60 + "\n")
        return await original_chat_completion(self, *args, **kwargs)

    AsyncInferenceClient.chat_completion = spy_chat_completion

    print(
        "\n[TEST] Sending request with a deliberately broken primary model (together/Qwen-DoesNotExist)..."
    )

    try:
        # Pass a model that definitely does not exist on Together to trigger a fast failure
        result = await gateway.generate_text(
            "Hi, say exactly 'FALLBACK_SUCCESS'", model="together/Qwen-DoesNotExist"
        )
        print("\n*** RESPONSE RECEIVED ***")
        print(result)
    finally:
        AsyncInferenceClient.chat_completion = original_chat_completion


if __name__ == "__main__":
    asyncio.run(test_live_fallback())
