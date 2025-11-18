# Bedrock RAG

A conversational assistant using AWS Bedrock with Knowledge Base retrieval for multi-step wizard flows.

## Architecture

```
User Query → FastAPI → Bedrock KB (retrieve) → Augment Prompt → Bedrock LLM → Response
```

**Components:**
- **LLM**: AWS Bedrock (default: Claude 3 Sonnet)
- **Knowledge Base**: Bedrock Knowledge Base (optional RAG)
- **Session Management**: In-memory (per session_id)
- **API**: FastAPI

## Prerequisites

1. AWS account with Bedrock access
2. Model access enabled for Claude 3 Sonnet
3. AWS credentials configured (`~/.aws/credentials` or environment variables)
4. (Optional) Bedrock Knowledge Base set up for RAG

## Setup

```bash
cd bedrock-rag
pip install -r requirements.txt
```

## Configuration

Set environment variables or use defaults:

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_REGION` | `us-east-1` | AWS region |
| `BEDROCK_MODEL_ID` | `anthropic.claude-3-sonnet-20240229-v1:0` | Model ID |
| `BEDROCK_KNOWLEDGE_BASE_ID` | `""` | Knowledge Base ID (leave empty to skip RAG) |
| `BEDROCK_TEMPERATURE` | `0.5` | Response randomness (0-1) |
| `BEDROCK_MAX_TOKENS` | `250` | Max response length |
| `BEDROCK_TOP_K` | `200` | Token sampling |
| `BEDROCK_TOP_P` | `0.1` | Nucleus sampling |
| `ASSISTANT_NAME` | `WizardBot` | Bot name |

## Run

```bash
uvicorn main:app --reload
```

API available at `http://localhost:8000`

## API Endpoints

### `POST /api/message`

Send user input and get a structured response.

**Request:**
```json
{
  "sessionId": "user-123",
  "userInputContext": {
    "step": "select_product",
    "userUtterance": "I want the premium option",
    "state": {
      "selectedOption": null,
      "configuredItems": [],
      "currentValue": null
    },
    "ui": {
      "options": ["basic", "standard", "premium"],
      "visible": ["product_list", "help_button"]
    }
  }
}
```

**Response:**
```json
{
  "text": "Great choice! The premium option includes...",
  "highlight": "premium",
  "nextStep": "configure_settings"
}
```

### `GET /api/conversation/{session_id}`

Get conversation history for a session.

**Response:**
```json
{
  "conversation": [
    {"role": "user", "text": "..."},
    {"role": "assistant", "text": "..."}
  ]
}
```

## How RAG Works Here

If you set `BEDROCK_KNOWLEDGE_BASE_ID`:

1. User message arrives
2. System retrieves relevant docs from Knowledge Base
3. Retrieved docs are added to system prompt as "Knowledge"
4. LLM generates response using both prompt and knowledge

If Knowledge Base ID is empty, it works as a regular chat assistant.

## Customizing

Edit `prompts.py` to customize:
- Assistant behavior
- Wizard flow steps
- JSON response format
- Instructions
