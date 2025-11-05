# Local RAG

A RAG (Retrieval-Augmented Generation) implementation using local models via Ollama and FAISS for vector storage.

## Architecture

```
User Query → FastAPI → Retrieve from FAISS → Augment Prompt → Ollama LLM → Response
```

**Components:**
- **LLM**: Ollama (default: llama3)
- **Embeddings**: Ollama (default: nomic-embed-text)
- **Vector Store**: FAISS (in-memory)
- **Framework**: LangChain
- **API**: FastAPI

## Prerequisites

1. Install [Ollama](https://ollama.ai)
2. Pull required models:
   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

## Setup

```bash
cd local-rag
pip install -r requirements.txt
```

## Configuration

Set environment variables or use defaults:

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | `llama3` | Ollama model for generation |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Ollama model for embeddings |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `SIMILARITY_TOP_K` | `5` | Number of similar docs to retrieve |
| `ASSISTANT_NAME` | `ShopBot` | Bot display name |
| `STORE_NAME` | `Artisan Store` | Store name in prompts |

## Run

```bash
uvicorn main:app --reload
```

API available at `http://localhost:8000`

## API Endpoints

### `GET /chat/first`
Get the initial greeting message.

**Response:**
```json
{"response": "Hi! I'm ShopBot, your Artisan Store assistant..."}
```

### `POST /chat`
Send a message and get a response.

**Request:**
```json
{
  "message": "I'm looking for a gift",
  "session_id": "user-123"
}
```

**Response:**
```json
{"response": "Great! Who is the gift for?"}
```

## Customizing Data

Replace files in `data/`:
- `sample_catalog.csv`: Product catalog (Link, Name, Category, Description, Options, Price)
- `sample_about.md`: Store information, policies, FAQs

Restart the server after updating data files.
