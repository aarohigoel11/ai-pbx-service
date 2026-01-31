from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.db import get_db
from app import models
from app.worker import process_call
import logging
import asyncio

logging.basicConfig(level=logging.INFO)

app = FastAPI()


@app.post("/v1/call/stream/{call_id}", status_code=202)
async def stream_packet(call_id: str, packet: dict, db: AsyncSession = Depends(get_db)):

    # Atomic get-or-create (race safe)
    result = await db.execute(select(models.Call).where(models.Call.id == call_id))
    call = result.scalars().first()

    if not call:
        try:
            call = models.Call(id=call_id)
            db.add(call)
            await db.commit()
            await db.refresh(call)
        except IntegrityError:
            await db.rollback()
            result = await db.execute(select(models.Call).where(models.Call.id == call_id))
            call = result.scalars().first()

    # Sequence validation
    if packet["sequence"] != call.last_sequence + 1:
        logging.warning(f"Missing packet for call {call_id}")

    new_packet = models.Packet(
        call_id=call_id,
        sequence=packet["sequence"],
        data=packet["data"],
        timestamp=packet["timestamp"]
    )

    db.add(new_packet)
    call.last_sequence = packet["sequence"]

    await db.commit()

    return {"status": "accepted"}


@app.post("/v1/call/complete/{call_id}")
async def complete_call(call_id: str):
    asyncio.create_task(process_call(call_id))
    return {"status": "processing"}


@app.get("/v1/call/{call_id}")
async def get_call(call_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Call).where(models.Call.id == call_id))
    call = result.scalars().first()

    return {
        "call_id": call.id,
        "state": call.state,
        "last_sequence": call.last_sequence
    }
