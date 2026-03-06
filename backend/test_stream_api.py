import asyncio
import httpx

async def test_stream():
    url = "http://127.0.0.1:6767/api/agent"
    payload = {"question": "帮我找找学校周围关于牛排的店铺, 给我推荐几家"}
    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream("POST", url, json=payload) as response:
            async for line in response.aiter_lines():
                if line:
                    print(line)

if __name__ == "__main__":
    asyncio.run(test_stream()) 