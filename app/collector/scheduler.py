
import time
import argparse
import fcntl
import os

from app.tools.system_info import collect_system_info
from app.storage.metrics_repository import save_system_metrics
from app.storage.database import init_db, DATABASE_PATH

from app.storage.collector_repository import (
    start_collector,
    record_collector_success,
    record_collector_error,
    stop_collector,
)


# 锁文件与 SQLite 数据库放在同一个目录
LOCK_FILE_PATH = DATABASE_PATH.parent / "qwenops.collector.lock"


def collect_once():
    """
    执行一次系统资源采集并保存到数据库。
    """
    system_info = collect_system_info()

    record_id = save_system_metrics(system_info)

    cpu = system_info["cpu"]["usage_percent"]
    memory = system_info["memory"]["usage_percent"]
    disk = system_info["disk"]["usage_percent"]

    print(
        f"[采集成功] "
        f"ID={record_id} | "
        f"CPU={cpu}% | "
        f"Memory={memory}% | "
        f"Disk={disk}%",
        flush=True
    )


def acquire_collector_lock():
    """
    获取 Collector 单实例文件锁。
    """
    LOCK_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    lock_file = open(LOCK_FILE_PATH, "a")

    try:
        fcntl.flock(
            lock_file.fileno(),
            fcntl.LOCK_EX | fcntl.LOCK_NB
        )
    except BlockingIOError:
        lock_file.close()
        return None

    lock_file.seek(0)
    lock_file.truncate()
    lock_file.write(f"PID={os.getpid()}\n")
    lock_file.flush()

    return lock_file


def run_scheduler(interval: int):
    """
    按指定间隔持续采集系统指标。
    """
    if interval <= 0:
        raise ValueError("采集间隔必须大于 0")

    lock_file = acquire_collector_lock()

    if lock_file is None:
        print(
            "[启动失败] 已有 Collector 实例正在运行，"
            "本次启动已取消。"
        )
        return

    pid = os.getpid()

    try:
        start_collector(pid, interval)

        print("Collector 单实例锁获取成功。")
        print(f"锁文件：{LOCK_FILE_PATH}")
        print(f"QwenOps 周期采集已启动，间隔：{interval} 秒")
        print("按 Ctrl+C 停止采集。")

        while True:
            start_time = time.monotonic()

            try:
                collect_once()
                record_collector_success()

            except Exception as exc:
                error_message = f"{type(exc).__name__}: {exc}"

                print(
                    f"[采集失败] {error_message}",
                    flush=True
                )

                try:
                    record_collector_error(error_message)
                except Exception as status_exc:
                    print(
                        f"[状态记录失败] {status_exc}",
                        flush=True
                    )

            elapsed = time.monotonic() - start_time
            sleep_time = max(0, interval - elapsed)

            time.sleep(sleep_time)

    except KeyboardInterrupt:
        print("\nQwenOps 周期采集已停止。")

    finally:
        try:
            stop_collector(pid)
        except Exception as exc:
            print(
                f"[停止状态记录失败] {exc}",
                flush=True
            )

        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        lock_file.close()

        print("Collector 单实例锁已释放。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="QwenOps 系统资源周期采集器"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="采集间隔，单位秒，默认 60 秒"
    )

    args = parser.parse_args()

    init_db()

    run_scheduler(args.interval)

