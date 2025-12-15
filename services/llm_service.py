import time
from typing import Dict, Any, Optional
from openai import OpenAI

from config.settings import settings
from core.logger import setup_logger
from core.constants import DEFAULT_ANALYTICS_SYSTEM_PROMPT
from entity.common import ErrorCode
from utils.message_utils import construct_llm_messages

logger = setup_logger(__name__)

class LLMInferenceService:
    def __init__(self):
        self.client: Optional[OpenAI] = None
        self._init_client()

    def _init_client(self):
        try:
            self.client = OpenAI(
                api_key=settings.OPENAI_API_KEY, 
                base_url=settings.VLLM_API_BASE
            )
            self.model_name = settings.MODEL_NAME
            logger.info(f"LLM Service Online: {self.model_name}")
        except Exception as e:
            logger.critical(f"LLM Service Init Failed: {e}")

    def generate_response(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes generation safely. 
        """
        if not self.client:
            return {
                "error": True, 
                "message": "LLM Service not initialized. Check server logs.", 
                "code": ErrorCode.SERVICE_UNAVAILABLE
            }

        req_id = payload.get("request_id", "unknown")
        start_ts = time.time()

        try:
            logger.debug(f"[{req_id}] Processing Request...")
            logger.info(f"[{req_id}] Payload: {payload}")

            # 1. Prepare Parameters
            messages = construct_llm_messages(payload, DEFAULT_ANALYTICS_SYSTEM_PROMPT)
            logger.info(f"[{req_id}] Constructed Messages: {messages}")
            
            params = {
                "model": self.model_name,
                "messages": messages,
                "temperature": payload.get("temperature", settings.TEMPERATURE),
                "top_p": payload.get("top_p", settings.TOP_P),
                "max_tokens": payload.get("max_tokens", settings.MAX_TOKENS),
                "extra_body": {"reasoning": {"enabled": True}}
            }

            # 2. Execute API Call
            response = self.client.chat.completions.create(**params)

            # 3. Validate Results
            if not response.choices:
                return {
                    "error": True, 
                    "message": "Model generated no content.", 
                    "code": ErrorCode.INTERNAL_SERVER_ERROR
                }

            # 4. Extract Usage
            usage = response.usage.model_dump() if response.usage else {}

            logger.info(f"[{req_id}] Success in {time.time() - start_ts:.3f}s")
            
            output = response.choices[0].message.content or ""
            logger.info(f"[{req_id}] Generated Response: {output}")

            return {
                "error": False,
                "response": output,
                "usage": usage,
                "model": self.model_name
            }

        except Exception as e:
            logger.error(f"[{req_id}] Generation Failed: {e} (Target: {settings.VLLM_API_BASE})")
            return {
                "error": True, 
                "message": str(e), 
                "code": ErrorCode.INTERNAL_SERVER_ERROR
            }
