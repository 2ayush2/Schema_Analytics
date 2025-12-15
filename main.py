from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from config.settings import settings
from api.health import router as health_router
from api.chat import router as chat_router

# --- App Definition ---
app = FastAPI(
    title="LLM Chat API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None
)

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# --- Routes ---
app.include_router(health_router)
app.include_router(chat_router)

# --- Entry Point ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host=settings.FASTAPI_HOST, 
        port=settings.FASTAPI_PORT, 
        reload=True
    )