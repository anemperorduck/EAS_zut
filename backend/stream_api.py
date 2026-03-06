from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from agent import stream

app = FastAPI()


class QuestionRequest(BaseModel):
    question: str
    image_path: str | None = None

@app.post("/api/agent")
async def agent_endpoint(request: QuestionRequest):
    full_question = request.question
    print(full_question)
    return StreamingResponse(
        stream(full_question),
        media_type="text/event-stream"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=6767)