
from fastapi import FastAPI

from app.api.routes.metrics import router as metrics_router


app = FastAPI(
    title="QwenOps API",
    description="AI-powered operations monitoring and diagnosis platform",
    version="0.1.0",
)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "QwenOps API",
        "version": "0.1.0",
    }


app.include_router(metrics_router)

