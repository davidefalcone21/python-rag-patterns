from fastapi import FastAPI
from pydantic import BaseModel

from rag_chain import get_rag_response, get_first_message

app = FastAPI(
    title="Local RAG API",
    description="RAG powered product assistant with Ollama and FAISS",
)


class ChatRequest(BaseModel):
    message: str
    session_id: str


class ChatResponse(BaseModel):
    response: str


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    response = get_rag_response(req.session_id, req.message)
    return ChatResponse(response=response)


@app.get("/chat/first", response_model=ChatResponse)
async def get_first_bot_message():
    return ChatResponse(response=get_first_message())
