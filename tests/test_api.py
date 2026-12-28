
from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


def test_health_check():
    """测试健康检查接口。"""

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["service"] == "QwenOps API"
    assert data["version"] == "0.1.0"


def test_get_system_metrics(monkeypatch):
    """测试系统指标接口。"""

    fake_metrics = {
        "timestamp": "2026-12-28T22:00:00+08:00",
        "system": {
            "hostname": "test-host",
            "platform": "Linux",
            "architecture": "x86_64",
        },
        "cpu": {
            "logical_cores": 8,
            "usage_percent": 10.0,
        },
        "memory": {
            "total_gib": 8.0,
            "used_gib": 2.0,
            "available_gib": 6.0,
            "usage_percent": 25.0,
        },
        "swap": {
            "total_gib": 2.0,
            "used_gib": 0.0,
            "usage_percent": 0.0,
        },
        "disk": {
            "mount_point": "/",
            "total_gib": 100.0,
            "used_gib": 20.0,
            "free_gib": 80.0,
            "usage_percent": 20.0,
        },
    }

    monkeypatch.setattr(
        "app.api.routes.metrics.collect_system_info",
        lambda: fake_metrics,
    )

    response = client.get("/api/metrics")

    assert response.status_code == 200

    data = response.json()

    assert data["cpu"]["usage_percent"] == 10.0
    assert data["memory"]["usage_percent"] == 25.0
    assert data["swap"]["usage_percent"] == 0.0
    assert data["disk"]["usage_percent"] == 20.0
    assert data["system"]["hostname"] == "test-host"

