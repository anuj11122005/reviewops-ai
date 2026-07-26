import asyncio
import os

from dotenv import load_dotenv
from huggingface_hub import AsyncInferenceClient

load_dotenv()


async def test_provider(provider, model):
    client = AsyncInferenceClient(provider=provider, token=os.getenv("HF_TOKEN"))
    try:
        _ = await client.chat_completion(
            messages=[{"role": "user", "content": "hi"}], model=model, max_tokens=10
        )
        print(f"SUCCESS: {provider}/{model}")
    except Exception as e:
        print(f"FAILED: {provider}/{model} - {e}")


async def main():
    models_to_test = [
        ("together", "Qwen/Qwen2.5-7B-Instruct"),
        ("novita", "meta-llama/Meta-Llama-3.1-8B-Instruct"),
        ("together", "meta-llama/Llama-3.3-70B-Instruct"),
        ("fireworks-ai", "meta-llama/Llama-3.1-8B-Instruct"),
        ("novita", "meta-llama/Llama-3.1-8B-Instruct"),
        ("together", "meta-llama/Meta-Llama-3.1-8B-Instruct"),
    ]
    for p, m in models_to_test:
        await test_provider(p, m)


if __name__ == "__main__":
    asyncio.run(main())
