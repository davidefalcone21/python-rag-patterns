import json
import logging

import boto3

from config import (
    AWS_REGION,
    MODEL_ID,
    KNOWLEDGE_BASE_ID,
    TEMPERATURE,
    MAX_TOKENS,
    TOP_K,
    TOP_P,
)
from prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

session_histories: dict[str, list] = {}

# Clients (created once, reused)
_bedrock_client = None
_kb_client = None


def get_bedrock_client():
    global _bedrock_client
    if _bedrock_client is None:
        _bedrock_client = boto3.client("bedrock-runtime", region_name=AWS_REGION)
    return _bedrock_client


def get_kb_client():
    global _kb_client
    if _kb_client is None:
        _kb_client = boto3.client("bedrock-agent-runtime", region_name=AWS_REGION)
    return _kb_client


def to_message(role: str, text: str) -> dict:
    return {
        "role": role,
        "content": [{"text": text}],
    }


def retrieve_from_knowledge_base(query: str) -> str:
    if not KNOWLEDGE_BASE_ID:
        return ""

    try:
        kb_client = get_kb_client()
        response = kb_client.retrieve(
            knowledgeBaseId=KNOWLEDGE_BASE_ID,
            retrievalQuery={"text": query},
        )
        passages = [doc["content"]["text"] for doc in response["retrievalResults"]]
        return "\n".join(passages)
    except Exception as err:
        logger.error(f"Knowledge Base retrieval error: {err}")
        return ""


def parse_response(response_text: str) -> dict:
    try:
        parsed = json.loads(response_text)
        if isinstance(parsed, dict):
            return {
                "text": parsed.get("text", response_text),
                "highlight": parsed.get("highlight"),
                "nextStep": parsed.get("nextStep"),
            }
    except json.JSONDecodeError:
        pass

    return {
        "text": response_text,
        "highlight": None,
        "nextStep": None,
    }


async def handle_user_message(session_id: str, user_input_context: dict) -> dict:
    if session_id not in session_histories:
        session_histories[session_id] = []

    user_input_json = json.dumps(user_input_context, ensure_ascii=False)
    user_utterance = user_input_context.get("userUtterance", "")

    session_histories[session_id].append(to_message("user", user_input_json))
    messages = session_histories[session_id]

    # Retrieve relevant knowledge
    retrieved_knowledge = retrieve_from_knowledge_base(user_utterance)

    # Build system prompt with knowledge
    if retrieved_knowledge:
        system_prompt = [{"text": f"{SYSTEM_PROMPT[0]['text']}\n\nKnowledge:\n{retrieved_knowledge}"}]
    else:
        system_prompt = SYSTEM_PROMPT

    bedrock_client = get_bedrock_client()

    try:
        response = bedrock_client.converse(
            modelId=MODEL_ID,
            system=system_prompt,
            messages=messages,
            inferenceConfig={
                "temperature": TEMPERATURE,
                "maxTokens": MAX_TOKENS,
            },
            additionalModelRequestFields={
                "top_k": TOP_K,
                "top_p": TOP_P,
            },
        )
    except Exception as err:
        logger.error(f"Bedrock error: {err}")
        return {
            "text": "Sorry, an error occurred. Please try again.",
            "highlight": None,
            "nextStep": None,
        }

    assistant_message = response["output"]["message"]

    if "content" not in assistant_message or not assistant_message["content"]:
        logger.error("No content in assistant message")
        return {
            "text": "Sorry, I didn't understand that.",
            "highlight": None,
            "nextStep": None,
        }

    assistant_text = assistant_message["content"][0]["text"]
    session_histories[session_id].append(assistant_message)

    return parse_response(assistant_text)


def get_conversation_history(session_id: str) -> list:
    if session_id not in session_histories:
        return []

    history = []
    for message in session_histories[session_id]:
        role = message.get("role")
        content = message.get("content", [])
        if content and isinstance(content, list):
            text = content[0].get("text", "")
            history.append({"role": role, "text": text})
    return history
