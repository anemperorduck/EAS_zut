import requests
import json
import time

def test_streaming_api(question: str, url: str = "http://localhost:5051/api/agent/stream"):
    """Test the streaming API by sending a question and printing responses."""
    print(f"\nTesting API with question: {question}")
    try:
        with requests.post(
            url,
            json={"question": question},
            headers={"Content-Type": "application/json"},
            stream=True
        ) as response:
            if response.status_code != 200:
                print(f"Error: Received status code {response.status_code}")
                print(response.text)
                return

            print("\n--- Streaming Response ---")
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        if data["type"] == "thought":
                            print(f"\n**Thought:** {data['content']}")
                        elif data["type"] == "action":
                            print(f"\n**Action:** {data['content']['tool_name']}")
                            print(f"**Action Input:** {data['content']['tool_input']}")
                        elif data["type"] == "observation":
                            if isinstance(data['content'], dict) or isinstance(data['content'], list):
                                print(f"\n**Observation (JSON):** {json.dumps(data['content'], indent=2, ensure_ascii=False)}")
                            else:
                                print(f"\n**Observation:** {data['content']}")
                        elif data["type"] == "final_answer":
                            print(f"\n**Final Answer:** {data['content']}")
                        elif data["type"] == "error":
                            print(f"\n**Error:** {data['content']}")
                        elif data["type"] == "status":
                            print(f"\n{data['content']}", end='')
                        elif data["type"] == "separator":
                            print(f"\n{data['content']}", end='')
                        elif data["type"] == "llm_raw_stream":
                            print(data['content'], end='', flush=True)
                        elif data["type"] == "stream_end":
                            print("\n--- Stream Ended ---")
                            break
                        else:
                            print(f"\n[Unknown Type: {data['type']}] {data['content']}")
                    except json.JSONDecodeError:
                        print(f"\n[Invalid JSON] {line.decode('utf-8')}")
                    except Exception as e:
                        print(f"\n[Error Parsing Response] {str(e)}")
    
    except Exception as e:
        print(f"\n[Request Error] {str(e)}")

if __name__ == "__main__":
    questions = ["人工智能学院的地点", "多少岁可以入党", "自动化学院的地点"]
    for i, question in enumerate(questions, 1):
        print(f"\n=== Test {i} ===")
        test_streaming_api(question)
        time.sleep(1)