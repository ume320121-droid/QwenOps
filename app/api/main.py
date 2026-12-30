
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.storage.database import init_db

from app.api.routes.metrics import router as metrics_router
from app.api.routes.history import router as history_router
from app.api.routes.trends import router as trends_router
from app.api.routes.diagnosis import router as diagnosis_router

from app.api.routes.collector import router as collector_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI 应用生命周期管理。

    启动时初始化数据库；
    关闭时执行后续需要的资源清理。
    """
    init_db()
    yield


app = FastAPI(
    title="QwenOps API",
    description="AI-powered operations monitoring and diagnosis platform",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "QwenOps API",
        "version": "0.1.0",
    }


app.include_router(metrics_router)
app.include_router(history_router)
app.include_router(trends_router)
app.include_router(diagnosis_router)
app.include_router(collector_router)
