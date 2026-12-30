
import sqlite3

import pytest

import app.storage.database as database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """使用独立临时数据库测试连接管理。"""
    test_db_path = tmp_path / "test_connection.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_db_path,
    )

    return test_db_path


def test_connection_commits_on_normal_exit(test_db):
    """正常退出时，事务应当提交。"""
    with database.get_connection() as conn:
        conn.execute(
            "CREATE TABLE test_records (value INTEGER)"
        )
        conn.execute(
            "INSERT INTO test_records (value) VALUES (?)",
            (100,),
        )

    # 使用新连接验证数据确实已经提交
    with sqlite3.connect(test_db) as check_conn:
        row = check_conn.execute(
            "SELECT value FROM test_records"
        ).fetchone()

    assert row[0] == 100



def test_connection_rolls_back_on_exception(test_db):
    """发生异常时，事务应当回滚。"""

    # 先在独立连接中创建表，避免 DDL 事务行为干扰测试
    with sqlite3.connect(test_db) as setup_conn:
        setup_conn.execute(
            "CREATE TABLE test_records (value INTEGER)"
        )

    with pytest.raises(RuntimeError):
        with database.get_connection() as conn:
            conn.execute(
                "INSERT INTO test_records (value) VALUES (?)",
                (200,),
            )

            raise RuntimeError("模拟数据库操作异常")

    # 验证 INSERT 已回滚
    with sqlite3.connect(test_db) as check_conn:
        row = check_conn.execute(
            "SELECT COUNT(*) FROM test_records"
        ).fetchone()

    assert row[0] == 0


def test_connection_is_closed_after_normal_exit(test_db):
    """正常退出后，连接应当关闭。"""
    with database.get_connection() as conn:
        conn.execute("SELECT 1")

    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_connection_is_closed_after_exception(test_db):
    """异常退出后，连接也应当关闭。"""
    conn = None

    with pytest.raises(RuntimeError):
        with database.get_connection() as conn:
            conn.execute("SELECT 1")
            raise RuntimeError("模拟异常")

    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_init_db_is_idempotent(test_db):
    """重复初始化数据库，不应删除已有数据。"""
    database.init_db()

    with database.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO system_metrics (
                timestamp,
                cpu_usage
            )
            VALUES (?, ?)
            """,
            ("2026-12-30T10:00:00", 35.0),
        )

    database.init_db()

    with database.get_connection() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM system_metrics
            """
        ).fetchone()

    assert row["total"] == 1
