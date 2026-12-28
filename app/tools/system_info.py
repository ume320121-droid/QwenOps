
import json
import platform
import socket
from datetime import datetime

import psutil


def bytes_to_gb(value: int) -> float:
    """将字节转换为 GiB。"""
    return round(value / (1024 ** 3), 2)


def collect_system_info() -> dict:
    """采集当前 Linux 系统资源信息。"""

    # CPU
    cpu_usage = psutil.cpu_percent(interval=1)

    # 内存
    memory = psutil.virtual_memory()

    # Swap
    swap = psutil.swap_memory()

    # 根目录磁盘
    disk = psutil.disk_usage("/")

    # CPU 信息
    cpu_count = psutil.cpu_count(logical=True)

    result = {
        "timestamp": datetime.now().astimezone().isoformat(),

        "system": {
            "hostname": socket.gethostname(),
            "platform": platform.platform(),
            "architecture": platform.machine()
        },

        "cpu": {
            "logical_cores": cpu_count,
            "usage_percent": cpu_usage
        },

        "memory": {
            "total_gib": bytes_to_gb(memory.total),
            "used_gib": bytes_to_gb(memory.used),
            "available_gib": bytes_to_gb(memory.available),
            "usage_percent": memory.percent
        },

        "swap": {
            "total_gib": bytes_to_gb(swap.total),
            "used_gib": bytes_to_gb(swap.used),
            "usage_percent": swap.percent
        },

        "disk": {
            "mount_point": "/",
            "total_gib": bytes_to_gb(disk.total),
            "used_gib": bytes_to_gb(disk.used),
            "free_gib": bytes_to_gb(disk.free),
            "usage_percent": disk.percent
        }
    }

    return result


if __name__ == "__main__":

    info = collect_system_info()

    print("\n========== Linux 系统资源报告 ==========\n")

    print(json.dumps(
        info,
        ensure_ascii=False,
        indent=4
    ))

