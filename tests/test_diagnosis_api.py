
import pytest

from fastapi.testclient import TestClient

from app.api.main import app
from app.api.routes import diagnosis


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_diagnosis_tasks():
    """每项测试开始前清空内存任务，避免相互影响。"""
    diagnosis.diagnosis_tasks.clear()
    yield
    diagnosis.diagnosis_tasks.clear()


def test_create_history_diagnosis(monkeypatch):
    """测试创建诊断任务及后台成功执行。"""

    fake_result = {
        "report": "系统运行正常。",
        "validation": {
            "passed": True,
            "failed_checks": 0,
        },
    }

    def fake_diagnose_with_history(history_limit=50):
        assert history_limit == 20
        return fake_result

    monkeypatch.setattr(
        diagnosis,
        "diagnose_with_history",
        fake_diagnose_with_history,
    )

    response = client.post(
        "/api/diagnosis/history?history_limit=20"
    )

    assert response.status_code == 202

    data = response.json()

    assert data["message"] == "历史诊断任务已创建"
    assert data["status"] == "pending"
    assert "task_id" in data

    task_id = data["task_id"]

    # TestClient 会等待后台任务执行完成。
    task_response = client.get(
        f"/api/diagnosis/history/{task_id}"
    )

    assert task_response.status_code == 200

    task = task_response.json()

    assert task["status"] == "completed"
    assert task["history_limit"] == 20
    assert task["result"] == fake_result
    assert task["error"] is None
    assert task["started_at"] is not None
    assert task["completed_at"] is not None


def test_history_diagnosis_task_failed(monkeypatch):
    """测试后台诊断失败时的任务状态。"""

    def fake_diagnose_with_history(history_limit=50):
        raise RuntimeError("模拟模型调用失败")

    monkeypatch.setattr(
        diagnosis,
        "diagnose_with_history",
        fake_diagnose_with_history,
    )

    response = client.post(
        "/api/diagnosis/history"
    )

    assert response.status_code == 202

    task_id = response.json()["task_id"]

    task_response = client.get(
        f"/api/diagnosis/history/{task_id}"
    )

    assert task_response.status_code == 200

    task = task_response.json()

    assert task["status"] == "failed"
    assert task["result"] is None
    assert task["error"] == "模拟模型调用失败"
    assert task["completed_at"] is not None


def test_get_nonexistent_diagnosis_task():
    """测试查询不存在的任务。"""

    response = client.get(
        "/api/diagnosis/history/nonexistent-task"
    )

    assert response.status_code == 404

    data = response.json()

    assert data["detail"]["error"] == "task_not_found"


def test_create_history_diagnosis_invalid_limit():
    """测试非法历史采样数量。"""

    response = client.post(
        "/api/diagnosis/history?history_limit=0"
    )

    assert response.status_code == 422


def test_create_history_diagnosis_limit_too_large():
    """测试超过最大历史采样数量。"""

    response = client.post(
        "/api/diagnosis/history?history_limit=501"
    )

    assert response.status_code == 422

