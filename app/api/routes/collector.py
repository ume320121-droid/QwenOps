from fastapi import APIRouter, HTTPException

from app.storage.collector_repository import get_collector_status


router = APIRouter(
    prefix="/api/collector",
    tags=["Collector"]
)


@router.get("/status")
def get_status():
    """
    获取 Collector 最近一次登记的运行状态。

    注意：这里返回的是数据库中的状态记录，
    不代表已经实时确认 Collector 进程仍然存活。
    """
    status = get_collector_status()

    if status is None:
        raise HTTPException(
            status_code=503,
            detail="Collector has not registered its status yet"
        )

    return status
