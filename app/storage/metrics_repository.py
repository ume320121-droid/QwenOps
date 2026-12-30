
from app.storage.database import get_connection


def save_system_metrics(system_info: dict) -> int:
    """
    保存一次系统资源采样数据。
    """
    system = system_info.get("system", {})
    cpu = system_info.get("cpu", {})
    memory = system_info.get("memory", {})
    swap = system_info.get("swap", {})
    disk = system_info.get("disk", {})

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO system_metrics (
                timestamp,
                hostname,
                platform,
                architecture,
                cpu_logical_cores,
                cpu_usage,
                memory_total_gib,
                memory_used_gib,
                memory_available_gib,
                memory_usage,
                swap_total_gib,
                swap_used_gib,
                swap_usage,
                disk_mount_point,
                disk_total_gib,
                disk_used_gib,
                disk_free_gib,
                disk_usage
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                system_info.get("timestamp"),
                system.get("hostname"),
                system.get("platform"),
                system.get("architecture"),
                cpu.get("logical_cores"),
                cpu.get("usage_percent"),
                memory.get("total_gib"),
                memory.get("used_gib"),
                memory.get("available_gib"),
                memory.get("usage_percent"),
                swap.get("total_gib"),
                swap.get("used_gib"),
                swap.get("usage_percent"),
                disk.get("mount_point"),
                disk.get("total_gib"),
                disk.get("used_gib"),
                disk.get("free_gib"),
                disk.get("usage_percent"),
            ),
        )

        return cursor.lastrowid


def get_recent_metrics(
    limit: int = 10,
    since: str | None = None,
) -> list[dict]:
    """
    查询最近的系统指标记录。

    since: 可选的 ISO 8601 时间下限。
    """
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("limit 必须是正整数")

    with get_connection() as conn:
        if since is None:
            rows = conn.execute(
                """
                SELECT *
                FROM system_metrics
                ORDER BY timestamp DESC, id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT *
                FROM system_metrics
                WHERE timestamp >= ?
                ORDER BY timestamp DESC, id DESC
                LIMIT ?
                """,
                (since, limit),
            ).fetchall()

    return [dict(row) for row in rows]


def get_metrics_count(since: str | None = None) -> int:
    """
    查询数据库中的采样记录总数。

    since: 可选的 ISO 8601 时间下限。
    """
    with get_connection() as conn:
        if since is None:
            row = conn.execute(
                "SELECT COUNT(*) AS total FROM system_metrics"
            ).fetchone()
        else:
            row = conn.execute(
                """
                SELECT COUNT(*) AS total
                FROM system_metrics
                WHERE timestamp >= ?
                """,
                (since,),
            ).fetchone()

    return row["total"]


def get_metric_history(
    metric: str,
    limit: int = 50
) -> list[dict]:
    """
    查询指定指标的历史变化数据。
    """
    metric_columns = {
        "cpu": "cpu_usage",
        "memory": "memory_usage",
        "swap": "swap_usage",
        "disk": "disk_usage",
    }

    if metric not in metric_columns:
        raise ValueError(
            "不支持的指标，可选：cpu、memory、swap、disk"
        )

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        raise ValueError("limit 必须是正整数")

    column = metric_columns[metric]

    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT timestamp, {column} AS value
            FROM system_metrics
            WHERE {column} IS NOT NULL
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        dict(row)
        for row in reversed(rows)
    ]


def get_latest_metrics() -> dict | None:
    """
    查询最新一次系统指标采样记录。
    """
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM system_metrics
            ORDER BY timestamp DESC, id DESC
            LIMIT 1
            """
        ).fetchone()

    return dict(row) if row else None
