
from datetime import datetime, timezone

from app.storage.database import get_connection


def _now() -> str:
    """返回当前 UTC 时间，使用 ISO 8601 格式。"""
    return datetime.now(timezone.utc).isoformat()


def start_collector(pid: int, interval_seconds: int) -> None:
    """登记 Collector 启动状态。"""
    now = _now()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO collector_status (
                id,
                pid,
                status,
                interval_seconds,
                started_at,
                last_heartbeat,
                last_success_at,
                last_error
            )
            VALUES (1, ?, 'running', ?, ?, ?, NULL, NULL)
            ON CONFLICT(id) DO UPDATE SET
                pid = excluded.pid,
                status = 'running',
                interval_seconds = excluded.interval_seconds,
                started_at = excluded.started_at,
                last_heartbeat = excluded.last_heartbeat,
                last_success_at = NULL,
                last_error = NULL
            """,
            (pid, interval_seconds, now, now),
        )


def update_collector_heartbeat() -> None:
    """更新 Collector 心跳。"""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE collector_status
            SET last_heartbeat = ?
            WHERE id = 1
            """,
            (_now(),),
        )


def record_collector_success() -> None:
    """记录最近一次成功采集。"""
    now = _now()

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE collector_status
            SET last_heartbeat = ?,
                last_success_at = ?,
                last_error = NULL
            WHERE id = 1
            """,
            (now, now),
        )


def record_collector_error(error: str) -> None:
    """记录最近一次采集异常。"""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE collector_status
            SET last_heartbeat = ?,
                last_error = ?
            WHERE id = 1
            """,
            (_now(), error[:2000]),
        )


def stop_collector(pid: int) -> None:
    """登记当前 Collector 正常停止。"""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE collector_status
            SET status = 'stopped',
                last_heartbeat = ?
            WHERE id = 1 AND pid = ?
            """,
            (_now(), pid),
        )


def get_collector_status() -> dict | None:
    """读取 Collector 状态。"""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM collector_status
            WHERE id = 1
            """
        ).fetchone()

    return dict(row) if row else None
