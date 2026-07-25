import os
import sys
import asyncio
sys.path.insert(0, os.path.dirname(__file__))

from app.core.config import get_settings
from app.model_gateway.gateway import ModelGateway

async def main():
    settings = get_settings()
    token = settings.hf_token
    print(f"Using token: {token[:10] if token else 'None'}...")
    
    gw = ModelGateway(hf_token=token)
    try:
        res = await gw.generate_text("say hello")
        print("Result:", res)
    except Exception as e:
        print(f"Error during generation: {e}")

if __name__ == "__main__":
    asyncio.run(main())
