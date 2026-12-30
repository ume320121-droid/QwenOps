import pytest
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
    """测试系统指标接口从数据库读取最新记录。"""

    fake_record = {
        "timestamp": "2026-12-28T22:00:00+08:00",
        "hostname": "test-host",
        "platform": "Linux",
        "architecture": "x86_64",
        "cpu_logical_cores": 8,
        "cpu_usage": 10.0,
        "memory_total_gib": 8.0,
        "memory_used_gib": 2.0,
        "memory_available_gib": 6.0,
        "memory_usage": 25.0,
        "swap_total_gib": 2.0,
        "swap_used_gib": 0.0,
        "swap_usage": 0.0,
        "disk_mount_point": "/",
        "disk_total_gib": 100.0,
        "disk_used_gib": 20.0,
        "disk_free_gib": 80.0,
        "disk_usage": 20.0,
    }

    call_count = 0

    def fake_get_latest_metrics():
        nonlocal call_count
        call_count += 1
        return fake_record

    monkeypatch.setattr(
        "app.api.routes.metrics.get_latest_metrics",
        fake_get_latest_metrics,
    )

    response = client.get("/api/metrics")

    assert response.status_code == 200

    data = response.json()

    assert data["timestamp"] == fake_record["timestamp"]
    assert data["cpu"]["logical_cores"] == 8
    assert data["cpu"]["usage_percent"] == 10.0
    assert data["memory"]["usage_percent"] == 25.0
    assert data["swap"]["usage_percent"] == 0.0
    assert data["disk"]["usage_percent"] == 20.0
    assert data["system"]["hostname"] == "test-host"

    # 确认 API 只查询一次最新记录。
    assert call_count == 1

def test_get_system_metrics_no_data(monkeypatch):
    """没有监控数据时，返回 503。"""

    monkeypatch.setattr(
        "app.api.routes.metrics.get_latest_metrics",
        lambda: None,
    )

    response = client.get("/api/metrics")

    assert response.status_code == 503
    assert response.json()["detail"] == "No metrics available yet"


def test_get_metrics_history(monkeypatch):
    """测试不指定时间范围时，保持原有历史查询行为。"""

    fake_records = [
        {
            "id": 2,
            "timestamp": "2026-12-28T22:00:00+08:00",
            "cpu_usage": 10.0,
            "memory_usage": 25.0,
        },
        {
            "id": 1,
            "timestamp": "2026-12-28T21:59:00+08:00",
            "cpu_usage": 8.0,
            "memory_usage": 24.0,
        },
    ]

    calls = {}

    def fake_get_recent_metrics(limit, since):
        calls["limit"] = limit
        calls["since"] = since
        return fake_records

    def fake_get_metrics_count(since):
        calls["count_since"] = since
        return 10

    monkeypatch.setattr(
        "app.api.routes.history.get_recent_metrics",
        fake_get_recent_metrics,
    )
    monkeypatch.setattr(
        "app.api.routes.history.get_metrics_count",
        fake_get_metrics_count,
    )

    response = client.get("/api/metrics/history?limit=2")

    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] == 10
    assert data["returned_records"] == 2
    assert data["limit"] == 2
    assert data["range"] is None
    assert len(data["items"]) == 2
    assert data["items"][0]["id"] == 2

    assert calls["limit"] == 2
    assert calls["since"] is None
    assert calls["count_since"] is None


@pytest.mark.parametrize(
    ("time_range", "expected_delta"),
    [
        ("30m", 30 * 60),
        ("1h", 60 * 60),
        ("6h", 6 * 60 * 60),
        ("24h", 24 * 60 * 60),
    ],
)
def test_get_metrics_history_time_range(
    monkeypatch,
    time_range,
    expected_delta,
):
    """测试四种时间范围都能生成正确的时间下限。"""

    from datetime import datetime, timedelta

    calls = {}

    def fake_get_recent_metrics(limit, since):
        calls["since"] = since
        return []

    def fake_get_metrics_count(since):
        calls["count_since"] = since
        return 0

    monkeypatch.setattr(
        "app.api.routes.history.get_recent_metrics",
        fake_get_recent_metrics,
    )
    monkeypatch.setattr(
        "app.api.routes.history.get_metrics_count",
        fake_get_metrics_count,
    )

    before = datetime.now().astimezone()

    response = client.get(
        f"/api/metrics/history?range={time_range}"
    )

    after = datetime.now().astimezone()

    assert response.status_code == 200

    data = response.json()

    assert data["range"] == time_range
    assert data["total_records"] == 0
    assert data["returned_records"] == 0

    since = datetime.fromisoformat(calls["since"])
    count_since = datetime.fromisoformat(calls["count_since"])

    assert since == count_since

    lower_bound = before - timedelta(seconds=expected_delta)
    upper_bound = after - timedelta(seconds=expected_delta)

    assert lower_bound <= since <= upper_bound


def test_metrics_history_invalid_range():
    """测试不支持的时间范围返回 422。"""

    response = client.get(
        "/api/metrics/history?range=7d"
    )

    assert response.status_code == 422


def test_metrics_history_invalid_limit():
    """测试历史数据接口的参数校验。"""

    response = client.get("/api/metrics/history?limit=0")

    assert response.status_code == 422


def test_get_all_trends(monkeypatch):
    """测试获取全部指标趋势接口。"""

    fake_trends = {
        "cpu": {
            "metric": "cpu",
            "sample_count": 10,
            "trend": "stable",
        },
        "memory": {
            "metric": "memory",
            "sample_count": 10,
            "trend": "stable",
        },
        "swap": {
            "metric": "swap",
            "sample_count": 10,
            "trend": "stable",
        },
        "disk": {
            "metric": "disk",
            "sample_count": 10,
            "trend": "stable",
        },
    }

    monkeypatch.setattr(
        "app.api.routes.trends.analyze_all_trends",
        lambda limit: fake_trends,
    )

    response = client.get("/api/trends?limit=10")

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 10
    assert set(data["items"].keys()) == {
        "cpu", "memory", "swap", "disk"
    }
    assert data["items"]["cpu"]["trend"] == "stable"


def test_get_single_metric_trend(monkeypatch):
    """测试获取单项指标趋势接口。"""

    fake_trend = {
        "metric": "cpu",
        "sample_count": 10,
        "trend": "increasing",
        "first_value": 10.0,
        "latest_value": 20.0,
    }

    monkeypatch.setattr(
        "app.api.routes.trends.analyze_metric_trend",
        lambda metric, limit: fake_trend,
    )

    response = client.get("/api/trends/cpu?limit=10")

    assert response.status_code == 200

    data = response.json()

    assert data["metric"] == "cpu"
    assert data["sample_count"] == 10
    assert data["trend"] == "increasing"


def test_get_unsupported_metric_trend():
    """测试不支持的指标返回 404。"""

    response = client.get("/api/trends/gpu")

    assert response.status_code == 404

    data = response.json()

    assert data["detail"]["error"] == "unsupported_metric"


def test_trends_invalid_limit():
    """测试趋势接口的 limit 参数校验。"""

    response = client.get("/api/trends/cpu?limit=0")

    assert response.status_code == 422

