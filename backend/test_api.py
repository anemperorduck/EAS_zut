import httpx
import asyncio

async def test_agent_api():
    url = "http://localhost:6767/api/agent"
    payload = {
        "question": "适合计算机专业的学科竞赛"
    }

    async with httpx.AsyncClient(timeout=None) as client:
        async with client.stream("POST", url, json=payload) as response:
            async for line in response.aiter_lines():
                if line:
                    print("Received:", line)

if __name__ == "__main__":
    asyncio.run(test_agent_api())
