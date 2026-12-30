from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


def test_get_collector_status(monkeypatch):
    """测试 Collector 状态接口正常返回。"""

    fake_status = {
        "id": 1,
        "pid": 1581,
        "status": "running",
        "interval_seconds": 10,
        "started_at": "2026-12-30T14:19:06+00:00",
        "last_heartbeat": "2026-12-30T14:19:47+00:00",
        "last_success_at": "2026-12-30T14:19:47+00:00",
        "last_error": None,
    }

    monkeypatch.setattr(
        "app.api.routes.collector.get_collector_status",
        lambda: fake_status,
    )

    response = client.get("/api/collector/status")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"
    assert data["pid"] == 1581
    assert data["interval_seconds"] == 10
    assert data["last_success_at"] is not None
    assert data["last_error"] is None


def test_get_collector_status_no_data(monkeypatch):
    """没有 Collector 状态记录时，返回 503。"""

    monkeypatch.setattr(
        "app.api.routes.collector.get_collector_status",
        lambda: None,
    )

    response = client.get("/api/collector/status")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Collector has not registered its status yet"
    )
