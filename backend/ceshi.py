import requests

url = "http://127.0.0.1:/api/chat"
headers = {
    "Content-Type": "application/json",
    "Authorization": 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc1MTEwNzQxMCwianRpIjoiOWE4NGVhYjMtNTNkZS00NWY2LTk1ZmYtNGMyYmZlZjNmMzhiIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjEiLCJuYmYiOjE3NTExMDc0MTAsImV4cCI6MTc1MTE5MzgxMH0.SQieBiFQJY6QHRUh8191nf8xIbOIdu4yR7NCdMpmhDA'
}
data = {
    "question": "适合计算机的学科竞赛",
    "category": "xueke"
}

with requests.post(url, json=data, headers=headers, stream=True) as resp:
    resp.raise_for_status()
    print("开始接收流式内容：")
    for chunk in resp.iter_content(chunk_size=16):
        if chunk:
            print(chunk.decode('utf-8'), end='', flush=True)