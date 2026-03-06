from flask import Flask, Response, request
import queue
import threading
import json
import re
from liu_agent import run_agent_stream, get_agent

app = Flask(__name__)

# Patterns for parsing LLM output
THOUGHT_PATTERN = re.compile(r"Thought:\s*(.*?)(?:\s*Action:|\s*Observation:|\s*Final Answer:|$)", re.DOTALL)
ACTION_PATTERN = re.compile(r"Action:\s*(\w+)\s*Action Input:\s*(.*?)(?:\s*Observation:|\s*Final Answer:|$)", re.DOTALL)
OBSERVATION_PATTERN = re.compile(r"Observation:\s*(.*?)(?:\s*Thought:|\s*Final Answer:|$)", re.DOTALL)
FINAL_ANSWER_PATTERN = re.compile(r"Final Answer:\s*(.*)", re.DOTALL)

def generate_stream(question: str):
    """Generate streaming response for the agent."""
    global _agent
    _agent = None  # Force reinitialization of the agent
    q = run_agent_stream(question)
    llm_raw_buffer = ""

    while True:
        try:
            message = q.get(timeout=10)  # Increased timeout to 10 seconds
            if message["type"] == "stream_end":
                yield json.dumps({"type": "stream_end", "content": "Stream ended"}) + "\n"
                break
            elif message["type"] == "final_answer":
                if llm_raw_buffer:
                    yield json.dumps({"type": "llm_raw_stream", "content": llm_raw_buffer}) + "\n"
                    llm_raw_buffer = ""
                yield json.dumps({"type": "final_answer", "content": message["content"]}) + "\n"
                yield json.dumps({"type": "stream_end", "content": "Stream ended"}) + "\n"
                break
            elif message["type"] == "error":
                if llm_raw_buffer:
                    yield json.dumps({"type": "llm_raw_stream", "content": llm_raw_buffer}) + "\n"
                    llm_raw_buffer = ""
                yield json.dumps({"type": "error", "content": message["content"]}) + "\n"
                yield json.dumps({"type": "stream_end", "content": "Stream ended due to error"}) + "\n"
                break
            elif message["type"] in ["status", "separator"]:
                yield json.dumps({"type": message["type"], "content": message["content"]}) + "\n"
            elif message["type"] == "llm_raw_stream":
                llm_raw_buffer += message["content"]

                # Try to parse and yield structured components
                thought_match = THOUGHT_PATTERN.match(llm_raw_buffer)
                if thought_match:
                    thought_text = thought_match.group(1).strip()
                    if thought_text:
                        yield json.dumps({"type": "thought", "content": thought_text}) + "\n"
                    llm_raw_buffer = llm_raw_buffer[thought_match.end():]

                action_match = ACTION_PATTERN.match(llm_raw_buffer)
                if action_match:
                    tool_name = action_match.group(1).strip()
                    tool_input = action_match.group(2).strip()
                    yield json.dumps({"type": "action", "content": {"tool_name": tool_name, "tool_input": tool_input}}) + "\n"
                    llm_raw_buffer = llm_raw_buffer[action_match.end():]

                observation_match = OBSERVATION_PATTERN.match(llm_raw_buffer)
                if observation_match:
                    obs_content = observation_match.group(1).strip()
                    try:
                        obs_json = json.loads(obs_content)
                        yield json.dumps({"type": "observation", "content": obs_json}) + "\n"
                    except json.JSONDecodeError:
                        yield json.dumps({"type": "observation", "content": obs_content}) + "\n"
                    llm_raw_buffer = llm_raw_buffer[observation_match.end():]

                if llm_raw_buffer:
                    yield json.dumps({"type": "llm_raw_stream", "content": llm_raw_buffer}) + "\n"
                    llm_raw_buffer = ""

        except queue.Empty:
            yield json.dumps({"type": "error", "content": "Queue empty, timeout or stream completed"}) + "\n"
            yield json.dumps({"type": "stream_end", "content": "Stream ended due to timeout"}) + "\n"
            break
        except Exception as e:
            yield json.dumps({"type": "error", "content": f"Error processing stream: {str(e)}"}) + "\n"
            yield json.dumps({"type": "stream_end", "content": "Stream ended due to error"}) + "\n"
            break

@app.route('/api/agent/stream', methods=['POST'])
def stream_agent():
    """Stream agent responses for a given question."""
    data = request.get_json()
    if not data or 'question' not in data:
        return Response(
            json.dumps({"error": "Missing 'question' in request body"}),
            status=400,
            mimetype='application/json'
        )

    question = data['question']
    return Response(generate_stream(question), mimetype='application/x-ndjson')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5051, debug=False)