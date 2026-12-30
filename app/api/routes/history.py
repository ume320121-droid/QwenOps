
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Query

from app.storage.metrics_repository import (
    get_recent_metrics,
    get_metrics_count,
)


router = APIRouter(
    prefix="/api/metrics",
    tags=["System Metrics"],
)


TIME_RANGES = {
    "30m": timedelta(minutes=30),
    "1h": timedelta(hours=1),
    "6h": timedelta(hours=6),
    "24h": timedelta(hours=24),
}


@router.get("/history")
def get_metrics_history(
    limit: int = Query(default=50, ge=1, le=500),
    range: str | None = Query(default=None),
):
    """
    获取历史系统监控记录。

    limit: 返回记录数量，范围 1-500。
    range: 可选时间范围，支持 30m、1h、6h、24h。
    """

    if range is not None and range not in TIME_RANGES:
        raise HTTPException(
            status_code=422,
            detail="Invalid range. Supported values: 30m, 1h, 6h, 24h",
        )

    since = None

    if range is not None:
        since = (
            datetime.now().astimezone() - TIME_RANGES[range]
        ).isoformat()

    records = get_recent_metrics(
        limit=limit,
        since=since,
    )

    total_records = get_metrics_count(since=since)

    return {
        "total_records": total_records,
        "returned_records": len(records),
        "limit": limit,
        "range": range,
        "items": records,
    }

