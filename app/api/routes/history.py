
from fastapi import APIRouter, Query

from app.storage.metrics_repository import (
    get_recent_metrics,
    get_metrics_count,
)


router = APIRouter(
    prefix="/api/metrics",
    tags=["System Metrics"],
)


@router.get("/history")
def get_metrics_history(
    limit: int = Query(default=50, ge=1, le=500),
):
    """
    获取历史系统监控记录。

    limit: 返回记录数量，范围 1-500。
    """

    records = get_recent_metrics(limit=limit)
    total_records = get_metrics_count()

    return {
        "total_records": total_records,
        "returned_records": len(records),
        "limit": limit,
        "items": records,
    }

