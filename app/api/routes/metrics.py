from fastapi import APIRouter, HTTPException

from app.storage.metrics_repository import get_latest_metrics


router = APIRouter(
    prefix="/api/metrics",
    tags=["System Metrics"]
)


@router.get("")
def get_system_metrics():
    """
    获取数据库中最新一次系统资源采样数据。
    API 只负责读取，不触发新的系统采集。
    """
    record = get_latest_metrics()

    if record is None:
        raise HTTPException(
            status_code=503,
            detail="No metrics available yet"
        )

    return {
        "timestamp": record["timestamp"],
        "system": {
            "hostname": record["hostname"],
            "platform": record["platform"],
            "architecture": record["architecture"],
        },
        "cpu": {
            "logical_cores": record["cpu_logical_cores"],
            "usage_percent": record["cpu_usage"],
        },
        "memory": {
            "total_gib": record["memory_total_gib"],
            "used_gib": record["memory_used_gib"],
            "available_gib": record["memory_available_gib"],
            "usage_percent": record["memory_usage"],
        },
        "swap": {
            "total_gib": record["swap_total_gib"],
            "used_gib": record["swap_used_gib"],
            "usage_percent": record["swap_usage"],
        },
        "disk": {
            "mount_point": record["disk_mount_point"],
            "total_gib": record["disk_total_gib"],
            "used_gib": record["disk_used_gib"],
            "free_gib": record["disk_free_gib"],
            "usage_percent": record["disk_usage"],
        },
    }
