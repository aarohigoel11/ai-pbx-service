import asyncio
import random

async def flaky_ai_call():
    await asyncio.sleep(random.randint(1, 3))
    if random.random() < 0.25:
        raise Exception("503 Service Unavailable")
    return {
        "transcript": "Customer sounded satisfied.",
        "sentiment": "positive"
    }
