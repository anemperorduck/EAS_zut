import asyncio
import httpx

async def test_stream():
    url = "http://127.0.0.1:5051/api/xueyuan/stream"
    payload = {"question": "自动化学院地点"}
    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream("POST", url, json=payload) as response:
            async for line in response.aiter_lines():
                if line:
                    print(line)

if __name__ == "__main__":
    asyncio.run(test_stream()) 