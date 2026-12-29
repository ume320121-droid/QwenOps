
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query

from app.diagnosis.history_diagnosis import diagnose_with_history


router = APIRouter(
    prefix="/api/diagnosis",
    tags=["AI Diagnosis"],
)


# 第一版使用内存保存任务状态。
# 服务重启后，任务记录会丢失。
diagnosis_tasks = {}


def get_current_time():
    """获取 UTC 时间。"""
    return datetime.now(timezone.utc).isoformat()


def run_diagnosis_task(task_id: str, history_limit: int):
    """
    在后台执行历史感知型 AI 诊断。
    更新任务状态和诊断结果。
    """

    task = diagnosis_tasks.get(task_id)

    if task is None:
        return

    task["status"] = "running"
    task["started_at"] = get_current_time()

    try:
        result = diagnose_with_history(
            history_limit=history_limit
        )

        task["result"] = result
        task["status"] = "completed"

    except Exception as exc:
        task["status"] = "failed"
        task["error"] = str(exc)

    finally:
        task["completed_at"] = get_current_time()


@router.post("/history", status_code=202)
def create_history_diagnosis(
    background_tasks: BackgroundTasks,
    history_limit: int = Query(default=50, ge=1, le=500),
):
    """
    创建历史感知型 AI 诊断任务。

    返回任务 ID，诊断在后台执行。
    """

    task_id = str(uuid4())

    diagnosis_tasks[task_id] = {
        "task_id": task_id,
        "status": "pending",
        "history_limit": history_limit,
        "created_at": get_current_time(),
        "started_at": None,
        "completed_at": None,
        "result": None,
        "error": None,
    }

    background_tasks.add_task(
        run_diagnosis_task,
        task_id,
        history_limit,
    )

    return {
        "message": "历史诊断任务已创建",
        "task_id": task_id,
        "status": "pending",
    }


@router.get("/history/{task_id}")
def get_history_diagnosis_task(task_id: str):
    """
    根据任务 ID 查询诊断状态和结果。
    """

    task = diagnosis_tasks.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "task_not_found",
                "message": "诊断任务不存在",
            },
        )

    return task

