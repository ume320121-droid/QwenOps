
import time
import argparse

from app.tools.system_info import collect_system_info
from app.storage.metrics_repository import save_system_metrics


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
        f"Disk={disk}%"
    )


def run_scheduler(interval: int):
    """
    按指定间隔持续采集系统指标。
    """
    if interval <= 0:
        raise ValueError("采集间隔必须大于 0")

    print(f"QwenOps 周期采集已启动，间隔：{interval} 秒")
    print("按 Ctrl+C 停止采集。")

    try:
        while True:
            start_time = time.monotonic()

            try:
                collect_once()
            except Exception as exc:
                print(f"[采集失败] {type(exc).__name__}: {exc}")

            elapsed = time.monotonic() - start_time
            sleep_time = max(0, interval - elapsed)

            time.sleep(sleep_time)

    except KeyboardInterrupt:
        print("\nQwenOps 周期采集已停止。")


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

    run_scheduler(args.interval)

