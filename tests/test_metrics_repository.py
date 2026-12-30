
import pytest

import app.storage.database as database
from app.storage.database import init_db
from app.storage.metrics_repository import (
    save_system_metrics,
    get_recent_metrics,
    get_metrics_count,
    get_metric_history,
    get_latest_metrics,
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
        "cpu":
        {
            "logical_cores": 8,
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
def test_get_latest_metrics(test_db):
    first = make_system_info(
        "2026-12-28T10:00:00",
        20, 40, 0, 50
    )
    latest = make_system_info(
        "2026-12-28T10:05:00",
        60, 70, 0, 50
    )

    save_system_metrics(first)
    save_system_metrics(latest)

    result = get_latest_metrics()

    assert result is not None
    assert result["timestamp"] == "2026-12-28T10:05:00"
    assert result["cpu_usage"] == 60
    assert result["cpu_logical_cores"] == 8


def test_get_latest_metrics_empty_database(test_db):
    result = get_latest_metrics()

    assert result is None

def test_get_recent_metrics_since(test_db):
    """只查询指定时间之后的记录，且包含时间边界。"""
    timestamps = [
        "2026-12-30T10:00:00",
        "2026-12-30T10:10:00",
        "2026-12-30T10:20:00",
    ]

    for i, timestamp in enumerate(timestamps):
        save_system_metrics(
            make_system_info(timestamp, 20 + i, 40, 0, 50)
        )

    result = get_recent_metrics(
        limit=10,
        since="2026-12-30T10:10:00",
    )

    assert len(result) == 2
    assert result[0]["timestamp"] == "2026-12-30T10:20:00"
    assert result[1]["timestamp"] == "2026-12-30T10:10:00"


def test_get_metrics_count_since(test_db):
    """统计指定时间之后的记录数量。"""
    timestamps = [
        "2026-12-30T10:00:00",
        "2026-12-30T10:10:00",
        "2026-12-30T10:20:00",
    ]

    for timestamp in timestamps:
        save_system_metrics(
            make_system_info(timestamp, 20, 40, 0, 50)
        )

    assert get_metrics_count(since="2026-12-30T10:10:00") == 2
    assert get_metrics_count() == 3


def test_get_recent_metrics_since_no_match(test_db):
    """时间范围内没有记录时返回空列表。"""
    save_system_metrics(
        make_system_info(
            "2026-12-30T10:00:00",
            20, 40, 0, 50,
        )
    )

    result = get_recent_metrics(
        since="2026-12-30T11:00:00",
    )

    assert result == []
