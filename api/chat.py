import uuid
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.concurrency import run_in_threadpool

from services.llm_service import LLMInferenceService
from entity.common import ErrorCode
from entity.schemas import ChatResponse, Choice, ChoiceMessage, UsageStats

router = APIRouter(prefix="/v1/chat", tags=["chat"])
llm_service = LLMInferenceService()

@router.post("/completions", response_model=ChatResponse)
async def create_chat_completion(request: Request):
    """
    Standard OpenAI Chat Completion Endpoint.
    """
    # 1. Parse Payload
    try:
        payload = await request.json()
    except Exception:
        payload = {}

    payload["request_id"] = f"req-{uuid.uuid4()}"

    # 2. Execute Service
    result = await run_in_threadpool(llm_service.generate_response, payload)

    # 3. Handle Errors
    if result.get("error"):
        return _error_response(result)

    # 4. Success
    return ChatResponse(
        model=result.get("model", "unknown"),
        choices=[Choice(message=ChoiceMessage(content=result.get("response", "")))],
        usage=UsageStats(**result.get("usage", {}))
    )

def _error_response(result: dict) -> JSONResponse:
    """Constructs a JSON error response from the service result."""
    # Default to 500 if code is missing or not an appropriate HTTP status
    code_enum = result.get("code", ErrorCode.INTERNAL_SERVER_ERROR)
    
    # ErrorCode enum values match HTTP status codes (e.g. 400, 500)
    # We cast to int to be safe.
    status_code = int(code_enum)
    if status_code < 400:
        status_code = 500

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "message": result.get("message", "An unexpected error occurred"),
                "type": "api_error", 
                "code": code_enum.name # Return the string name (e.g. "INTERNAL_SERVER_ERROR") for clarity, or .value for int
            }
        }
    )
