
import pytest

from app.storage.database import get_connection
from app.storage.collector_repository import (
    start_collector,
    update_collector_heartbeat,
    record_collector_success,
    record_collector_error,
    stop_collector,
    get_collector_status,
)


@pytest.fixture
def collector_db(tmp_path, monkeypatch):
    """为每个测试创建独立的 SQLite 数据库。"""
    import app.storage.database as database

    db_path = tmp_path / "test.db"

    monkeypatch.setattr(database, "DATABASE_PATH", db_path)

    with database.get_connection() as conn:
        conn.execute("""
            CREATE TABLE collector_status (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                pid INTEGER,
                status TEXT NOT NULL,
                interval_seconds INTEGER,
                started_at TEXT,
                last_heartbeat TEXT,
                last_success_at TEXT,
                last_error TEXT
            )
        """)

    return db_path


def read_status():
    """读取测试数据库中的 Collector 状态。"""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM collector_status WHERE id = 1"
        ).fetchone()

    return dict(row) if row else None


def test_start_collector(collector_db):
    start_collector(pid=1234, interval_seconds=10)

    status = get_collector_status()

    assert status["pid"] == 1234
    assert status["status"] == "running"
    assert status["interval_seconds"] == 10
    assert status["started_at"] is not None
    assert status["last_heartbeat"] is not None
    assert status["last_success_at"] is None
    assert status["last_error"] is None


def test_update_collector_heartbeat(collector_db):
    start_collector(pid=1234, interval_seconds=10)

    old_heartbeat = get_collector_status()["last_heartbeat"]

    update_collector_heartbeat()

    new_heartbeat = get_collector_status()["last_heartbeat"]

    assert new_heartbeat >= old_heartbeat


def test_record_collector_success(collector_db):
    start_collector(pid=1234, interval_seconds=10)
    record_collector_error("previous error")

    record_collector_success()

    status = get_collector_status()

    assert status["last_success_at"] is not None
    assert status["last_error"] is None
    assert status["last_heartbeat"] is not None


def test_record_collector_error(collector_db):
    start_collector(pid=1234, interval_seconds=10)

    record_collector_error("database connection failed")

    status = get_collector_status()

    assert status["last_error"] == "database connection failed"
    assert status["status"] == "running"


def test_stop_collector(collector_db):
    start_collector(pid=1234, interval_seconds=10)

    stop_collector(pid=1234)

    status = get_collector_status()

    assert status["status"] == "stopped"


def test_stop_collector_does_not_affect_other_pid(collector_db):
    start_collector(pid=1234, interval_seconds=10)

    stop_collector(pid=5678)

    status = get_collector_status()

    assert status["status"] == "running"
    assert status["pid"] == 1234


def test_get_collector_status_without_record(collector_db):
    assert get_collector_status() is None


def test_start_collector_resets_previous_state(collector_db):
    start_collector(pid=1234, interval_seconds=10)
    record_collector_success()
    record_collector_error("old error")

    start_collector(pid=5678, interval_seconds=20)

    status = get_collector_status()

    assert status["pid"] == 5678
    assert status["status"] == "running"
    assert status["interval_seconds"] == 20
    assert status["last_success_at"] is None
    assert status["last_error"] is None
