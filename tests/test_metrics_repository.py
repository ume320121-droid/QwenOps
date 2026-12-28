
import pytest

import app.storage.database as database
from app.storage.database import init_db
from app.storage.metrics_repository import (
    save_system_metrics,
    get_recent_metrics,
    get_metrics_count,
    get_metric_history,
)


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """
    每个测试使用独立的临时数据库，
    避免污染项目真实历史数据。
    """
    test_db_path = tmp_path / "test_qwenops.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_db_path
    )

    init_db()
    return test_db_path


def make_system_info(timestamp, cpu, memory, swap, disk):
    return {
        "timestamp": timestamp,
        "system": {
            "hostname": "test-host",
            "platform": "Linux",
            "architecture": "x86_64",
        },
        "cpu": {
            "usage_percent": cpu,
        },
        "memory": {
            "total_gib": 8.0,
            "used_gib": 4.0,
            "available_gib": 4.0,
            "usage_percent": memory,
        },
        "swap": {
            "total_gib": 2.0,
            "used_gib": 0.0,
            "usage_percent": swap,
        },
        "disk": {
            "mount_point": "/",
            "total_gib": 100.0,
            "used_gib": 30.0,
            "free_gib": 70.0,
            "usage_percent": disk,
        },
    }


def test_save_system_metrics(test_db):
    data = make_system_info(
        "2026-12-28T10:00:00",
        30, 40, 0, 50
    )

    record_id = save_system_metrics(data)

    assert record_id == 1
    assert get_metrics_count() == 1


def test_get_recent_metrics(test_db):
    for i in range(3):
        data = make_system_info(
            f"2026-12-28T10:0{i}:00",
            20 + i, 40, 0, 50
        )
        save_system_metrics(data)

    result = get_recent_metrics(2)

    assert len(result) == 2
    assert result[0]["cpu_usage"] == 22
    assert result[1]["cpu_usage"] == 21


def test_get_metric_history(test_db):
    for i in range(3):
        data = make_system_info(
            f"2026-12-28T10:0{i}:00",
            20 + i, 40, 0, 50
        )
        save_system_metrics(data)

    result = get_metric_history("cpu", 10)

    assert len(result) == 3
    assert result[0]["value"] == 20
    assert result[-1]["value"] == 22


def test_invalid_metric(test_db):
    with pytest.raises(ValueError):
        get_metric_history("network")


def test_invalid_limit(test_db):
    with pytest.raises(ValueError):
        get_recent_metrics(0)

    with pytest.raises(ValueError):
        get_metric_history("cpu", -1)

