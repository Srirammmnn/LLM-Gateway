from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_client import make_asgi_app
from app.routers.chat import router as chat_router
from app.cache import redis_client

app = FastAPI(title="LLM Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)

# Include Routers
app.include_router(chat_router)

@app.on_event("startup")
async def startup_event():
    # Test Redis connection on startup
    await redis_client.ping()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Mount frontend
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
