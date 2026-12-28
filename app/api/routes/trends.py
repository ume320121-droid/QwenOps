
from fastapi import APIRouter, HTTPException, Query

from app.analysis.trend_analyzer import (
    SUPPORTED_METRICS,
    analyze_metric_trend,
    analyze_all_trends,
)


router = APIRouter(
    prefix="/api/trends",
    tags=["Trend Analysis"],
)


@router.get("")
def get_all_trends(
    limit: int = Query(default=50, ge=1, le=500),
):
    """获取所有系统指标的历史趋势。"""

    return {
        "limit": limit,
        "items": analyze_all_trends(limit=limit),
    }


@router.get("/{metric}")
def get_metric_trend(
    metric: str,
    limit: int = Query(default=50, ge=1, le=500),
):
    """获取指定系统指标的历史趋势。"""

    if metric not in SUPPORTED_METRICS:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "unsupported_metric",
                "message": (
                    f"不支持的指标：{metric}，"
                    f"可选指标：{', '.join(SUPPORTED_METRICS)}"
                ),
            },
        )

    return analyze_metric_trend(
        metric=metric,
        limit=limit,
    )

