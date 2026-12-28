
import sqlite3
from pathlib import Path


# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# SQLite 数据库文件
DATABASE_PATH = PROJECT_ROOT / "data" / "qwenops.db"


def get_connection():
    """
    创建 SQLite 数据库连接。
    """
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def init_db():
    """
    初始化数据库，创建历史系统指标表。
    """
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                -- 采样时间
                timestamp TEXT NOT NULL,

                -- 系统基本信息
                hostname TEXT,
                platform TEXT,
                architecture TEXT,

                -- CPU
                cpu_usage REAL,

                -- 内存
                memory_total_gib REAL,
                memory_used_gib REAL,
                memory_available_gib REAL,
                memory_usage REAL,

                -- Swap
                swap_total_gib REAL,
                swap_used_gib REAL,
                swap_usage REAL,

                -- 磁盘
                disk_mount_point TEXT,
                disk_total_gib REAL,
                disk_used_gib REAL,
                disk_free_gib REAL,
                disk_usage REAL
            )
        """)

        # 为时间查询建立索引
        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_system_metrics_timestamp
            ON system_metrics(timestamp)
        """)

    print(f"数据库初始化成功：{DATABASE_PATH}")


if __name__ == "__main__":
    init_db()

