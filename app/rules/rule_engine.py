
"""
QwenOps - Linux System Rule Engine

负责根据系统指标进行确定性的阈值检测。
不依赖大模型，可以独立运行和测试。
"""

from typing import Any


# 实验用阈值，后续可以配置化
THRESHOLDS = {
    "cpu": {
        "warning": 70.0,
        "critical": 85.0
    },
    "memory": {
        "warning": 80.0,
        "critical": 90.0
    },
    "disk": {
        "warning": 80.0,
        "critical": 90.0
    },
    "swap": {
        "warning": 50.0,
        "critical": 80.0
    }
}


def check_metric(
    name: str,
    value: float,
    thresholds: dict
) -> dict:
    """
    检查单项指标并返回检测结果。
    """

    if value >= thresholds["critical"]:
        status = "critical"
        message = f"{name} 达到严重阈值"

    elif value >= thresholds["warning"]:
        status = "warning"
        message = f"{name} 达到警告阈值"

    else:
        status = "normal"
        message = f"{name} 运行正常"

    return {
        "metric": name,
        "value": round(value, 2),
        "unit": "%",
        "status": status,
        "message": message,
        "thresholds": thresholds.copy()
    }


def analyze_system(system_info: dict) -> dict:
    """
    分析系统资源指标。

    Args:
        system_info: collect_system_info() 返回的数据

    Returns:
        包含整体状态和各项检测结果的字典
    """

    cpu = system_info["cpu"]["usage_percent"]

    memory = system_info["memory"]["usage_percent"]

    disk = system_info["disk"]["usage_percent"]

    swap = system_info["swap"]["usage_percent"]

    checks = [
        check_metric("CPU", cpu, THRESHOLDS["cpu"]),
        check_metric("Memory", memory, THRESHOLDS["memory"]),
        check_metric("Disk", disk, THRESHOLDS["disk"]),
        check_metric("Swap", swap, THRESHOLDS["swap"])
    ]

    critical_count = sum(
        item["status"] == "critical"
        for item in checks
    )

    warning_count = sum(
        item["status"] == "warning"
        for item in checks
    )

    if critical_count > 0:
        overall_status = "critical"

    elif warning_count > 0:
        overall_status = "warning"

    else:
        overall_status = "normal"

    return {
        "overall_status": overall_status,
        "summary": {
            "total_checks": len(checks),
            "normal": len(checks) - critical_count - warning_count,
            "warning": warning_count,
            "critical": critical_count
        },
        "checks": checks
    }


if __name__ == "__main__":

    from app.tools.system_info import collect_system_info

    print("\n========== QwenOps 规则引擎 ==========\n")

    system_info = collect_system_info()

    result = analyze_system(system_info)

    import json

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=4
    ))

