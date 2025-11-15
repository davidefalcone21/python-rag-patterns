from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from bedrock_client import handle_user_message, get_conversation_history

app = FastAPI(
    title="Bedrock RAG API",
    description="Multi-step wizard assistant with AWS Bedrock Knowledge Base",
)


@app.post("/api/message")
async def wizard_message(request: Request):
    data = await request.json()

    session_id = data.get("sessionId")
    user_input_context = data.get("userInputContext")

    if not session_id or not user_input_context:
        return JSONResponse(
            {"error": "sessionId and userInputContext are required"},
            status_code=400,
        )

    response = await handle_user_message(session_id, user_input_context)
    return JSONResponse(response)


@app.get("/api/conversation/{session_id}")
async def conversation_history(session_id: str):
    history = get_conversation_history(session_id)

    if not history:
        return JSONResponse(
            {"error": "No conversation found for this session"},
            status_code=404,
        )

    return JSONResponse({"conversation": history})
