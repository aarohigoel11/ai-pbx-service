import pytest
import asyncio
from httpx import AsyncClient
from httpx import ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_race_condition_same_packet():
    payload = {
        "sequence": 1,
        "data": "abc",
        "timestamp": 123.4
    }

    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await asyncio.gather(
            client.post("/v1/call/stream/race123", json=payload),
            client.post("/v1/call/stream/race123", json=payload),
        )

        response = await client.get("/v1/call/race123")
        data = response.json()

        assert data["call_id"] == "race123"
