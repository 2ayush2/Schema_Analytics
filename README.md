# Generic Chatbot API

A flexible, production-ready FastAPI service for LLM text generation. It is designed to be frontend-agnostic, accepting any JSON payload and converting it into a standard OpenAI-compatible response.

## Features

- **Frontend Agnostic**: Accepts any JSON structure.
- **OpenAI Compatible**: Returns standard `v1/chat/completions` JSON responses.
- **Robust**: Handles nested payloads, missing keys, and internal errors gracefully.
- **Production Ready**: Structured with Service/Controller layers, centralized logging, and error handling.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configuration**
   Create a `.env` file (or use defaults):
   ```env
   VLLM_API_BASE=http://localhost:8000/v1
   MODEL_NAME=your/model-name
   LOG_LEVEL=info
   ```

3. **Run Server**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8001
   ```

## Usage

### Endpoint
`POST /v1/chat/completions`

### Example Tests

You can test with ANY payload structure. The API will stringify your payload and ask the LLM to process it.

**1. Standard OpenAI Format**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Hello!"}
    ]
  }'
```

**2. Custom Frontend Payload**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
        "user_query": "Explain quantum physics",
        "context": ["Document 1 content..."],
        "metadata": {"user_id": 123}
    }
  }'
```

**3. Simple String Input**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Just a simple prompt"
  }'
```
