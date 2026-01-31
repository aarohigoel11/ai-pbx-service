import asyncio
from app.ai_mock import flaky_ai_call
from app.state_machine import CallState, transition
from app import models
from app.db import AsyncSessionLocal


async def process_call(call_id: str):
    async with AsyncSessionLocal() as session:

        call = await session.get(models.Call, call_id)

        # move to COMPLETED first
        call.state = transition(call.state, CallState.COMPLETED)
        await session.commit()

        # now move to PROCESSING_AI
        call.state = transition(call.state, CallState.PROCESSING_AI)
        await session.commit()

        retries = 5

        for i in range(retries):
            try:
                result = await flaky_ai_call()

                ai = models.AIResult(
                    call_id=call_id,
                    transcript=result["transcript"],
                    sentiment=result["sentiment"],
                    status="SUCCESS"
                )
                session.add(ai)

                call.state = transition(call.state, CallState.ARCHIVED)
                await session.commit()
                return

            except Exception:
                await asyncio.sleep(2 ** i)

        call.state = transition(call.state, CallState.FAILED)
        await session.commit()
