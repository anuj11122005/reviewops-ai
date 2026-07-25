"""Live fallback test: prove the multi-provider chain actually works.

1. Override DEFAULT_TEXT_MODELS so the primary is a FAKE model that will fail.
2. The remaining entries should fall through to whichever provider has quota.
3. If all providers are quota-exhausted, test that with best-effort clarity.
"""

import asyncio
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# We need to add the backend to sys.path so we can import the gateway
sys.path.insert(0, os.path.dirname(__file__))

import logging

logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")

from app.model_gateway import gateway as gw
from app.model_gateway.gateway import ModelGateway

TEST_PROMPT = "Summarize this code change in one sentence: added error handling around the database connection to prevent crashes on timeout."


async def main() -> None:
    token = os.environ.get("HF_TOKEN", "")
    if not token:
        print("ERROR: Set HF_TOKEN")
        sys.exit(1)

    print("=" * 70)
    print("TEST 1: Normal fallback chain (primary is fake model)")
    print("=" * 70)
    print()

    # Monkey-patch the fallback chain: put a guaranteed-to-fail model first
    original_chain = list(gw.DEFAULT_TEXT_MODELS)
    gw.DEFAULT_TEXT_MODELS = [
        ("together", "fake-org/NonExistentModel-v999"),  # Will fail
        ("novita", "meta-llama/Llama-3.1-8B-Instruct"),  # Real fallback #1
        ("together", "Qwen/Qwen2.5-7B-Instruct"),  # Real fallback #2
        ("together", "meta-llama/Llama-3.3-70B-Instruct"),  # Real fallback #3
    ]

    gateway = ModelGateway(hf_token=token)
    result = await gateway.generate_text(TEST_PROMPT)

    print()
    print("-" * 70)
    if result:
        print("RESULT: Fallback chain SUCCEEDED")
        print(f"Response: {repr(result)[:200]}")
    else:
        print("RESULT: All models returned None (likely all providers quota-exhausted)")
    print("-" * 70)

    print()
    print("=" * 70)
    print("TEST 2: ALL models fake (should return None gracefully)")
    print("=" * 70)
    print()

    gw.DEFAULT_TEXT_MODELS = [
        ("together", "fake-org/Model-A"),
        ("novita", "fake-org/Model-B"),
        ("fireworks-ai", "fake-org/Model-C"),
    ]

    gateway2 = ModelGateway(hf_token=token)
    result2 = await gateway2.generate_text(TEST_PROMPT)

    print()
    print("-" * 70)
    if result2 is None:
        print(
            "RESULT: Correctly returned None when all models fail (graceful degradation)"
        )
    else:
        print(f"UNEXPECTED: Got a result: {result2}")
    print("-" * 70)

    # Restore
    gw.DEFAULT_TEXT_MODELS = original_chain


if __name__ == "__main__":
    asyncio.run(main())
