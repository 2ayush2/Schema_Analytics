import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # --- Service Config ---
    VLLM_API_BASE: str = os.getenv("VLLM_API_BASE", "http://localhost:8000/v1")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "default-model")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "EMPTY")
    
    # --- Output ---
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "info").lower()
    
    # --- Server ---
    FASTAPI_HOST: str = os.getenv("FASTAPI_HOST", "0.0.0.0")
    FASTAPI_PORT: int = int(os.getenv("FASTAPI_PORT", 8001))
    
    # --- Generation defaults ---
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", 0.7))
    TOP_P: float = float(os.getenv("TOP_P", 0.9))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", 128))

settings = Settings()