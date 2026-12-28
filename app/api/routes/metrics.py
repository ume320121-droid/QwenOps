
from fastapi import APIRouter

from app.tools.system_info import collect_system_info


router = APIRouter(
    prefix="/api/metrics",
    tags=["System Metrics"]
)


@router.get("")
def get_system_metrics():
    """
    获取当前 Linux 系统资源指标。
    """
    return collect_system_info()

