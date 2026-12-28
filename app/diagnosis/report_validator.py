
import re
from typing import Any


METRIC_NAMES = {
    "cpu": "CPU",
    "memory": "Memory",
    "swap": "Swap",
    "disk": "Disk",
}


def _extract_number(text: str, label: str) -> float | None:
    """
    从指定标签附近提取百分比数值。
    例如：CPU 使用率：12.5%
    """
    pattern = (
        rf"{re.escape(label)}"
        rf"[^\n：:]*[：:]?\s*"
        rf"(-?\d+(?:\.\d+)?)\s*%"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    return float(match.group(1))


def _check_number(
    checks: list,
    text: str,
    label: str,
    expected: float,
    tolerance: float = 0.02,
) -> None:
    """检查报告中的数值是否与 Python 数据一致。"""

    actual = _extract_number(text, label)

    if actual is None:
        checks.append({
            "type": "missing_value",
            "field": label,
            "expected": expected,
            "actual": None,
            "passed": False,
            "message": f"报告中未找到 {label} 对应的百分比数值",
        })
        return

    passed = abs(actual - expected) <= tolerance

    checks.append({
        "type": "numeric_consistency",
        "field": label,
        "expected": expected,
        "actual": actual,
        "passed": passed,
        "message": (
            f"{label} 数值一致"
            if passed
            else f"{label} 数值不一致"
        ),
    })


def validate_report(
    report: str,
    system_info: dict,
    rule_result: dict,
    trend_result: dict,
) -> dict:
    """
    校验 AI 诊断报告与 Python 原始数据的一致性。

    返回结构化校验结果。
    """

    if not isinstance(report, str) or not report.strip():
        return {
            "passed": False,
            "total_checks": 1,
            "passed_checks": 0,
            "failed_checks": 1,
            "checks": [{
                "type": "empty_report",
                "field": "report",
                "expected": "非空字符串",
                "actual": report,
                "passed": False,
                "message": "AI 诊断报告为空",
            }],
        }

    checks = []

    # 一、检查当前系统资源数值
    for metric, display_name in METRIC_NAMES.items():
        if metric not in system_info:
            continue

        expected = system_info[metric].get("usage_percent")

        if expected is None:
            continue

        _check_number(
            checks,
            report,
            display_name,
            float(expected),
        )

    # 二、检查规则引擎总体状态
    expected_status = rule_result.get("overall_status")

    if expected_status:
        status_pattern = (
            r"总体状态[^\n]*"
            r"(normal|warning|critical|正常|警告|严重)"
        )

        match = re.search(
            status_pattern,
            report,
            re.IGNORECASE,
        )

        actual_status = match.group(1) if match else None

        status_mapping = {
            "正常": "normal",
            "警告": "warning",
            "严重": "critical",
        }

        if actual_status:
            actual_status = status_mapping.get(
                actual_status,
                actual_status.lower(),
            )

        checks.append({
            "type": "status_consistency",
            "field": "overall_status",
            "expected": expected_status,
            "actual": actual_status,
            "passed": actual_status == expected_status,
            "message": (
                "总体状态一致"
                if actual_status == expected_status
                else "总体状态不一致或无法识别"
            ),
        })

    # 三、检查规则引擎各项状态
    for item in rule_result.get("checks", []):
        metric_name = item.get("metric")
        expected_status = item.get("status")

        if not metric_name or not expected_status:
            continue

        checks.append({
            "type": "rule_status_reference",
            "field": metric_name,
            "expected": expected_status,
            "actual": None,
            "passed": None,
            "message": (
                "该指标规则状态已提供给校验器；"
                "第一版暂不自动判断正文语义"
            ),
        })

    # 四、检查历史趋势数据的基本完整性
    for metric, trend in trend_result.items():
        if not isinstance(trend, dict):
            continue

        if trend.get("sample_count", 0) < 2:
            continue

        for field in (
            "first_value",
            "latest_value",
            "change",
            "change_per_hour",
            "regression_slope_per_hour",
            "r_squared",
        ):
            expected = trend.get(field)

            if expected is None:
                continue

            checks.append({
                "type": "historical_data_reference",
                "field": f"{metric}.{field}",
                "expected": expected,
                "actual": None,
                "passed": None,
                "message": (
                    "历史数据已提供给校验器；"
                    "第一版暂不自动判断正文语义"
                ),
            })

    # 五、检查报告是否出现未经采集的内容声明
    unsupported_claims = [
        r"已经检查了.*日志",
        r"已经检查了.*进程",
        r"已经检查了.*网络",
        r"物理\s*SSD\s*(?:剩余|容量)",
        r"Windows\s*物理磁盘\s*(?:剩余|容量)",
    ]

    for pattern in unsupported_claims:
        match = re.search(
            pattern,
            report,
            re.IGNORECASE,
        )

        if match:
            checks.append({
                "type": "unsupported_claim",
                "field": "unsupported_evidence",
                "expected": "不得声称检查未采集的信息",
                "actual": match.group(0),
                "passed": False,
                "message": "报告可能包含未经采集的数据声明",
            })

    passed_checks = sum(
        item["passed"] is True
        for item in checks
    )

    failed_checks = sum(
        item["passed"] is False
        for item in checks
    )

    review_checks = sum(
        item["passed"] is None
        for item in checks
    )

    return {
        "passed": failed_checks == 0,
        "total_checks": len(checks),
        "passed_checks": passed_checks,
        "failed_checks": failed_checks,
        "review_checks": review_checks,
        "checks": checks,
    }


if __name__ == "__main__":
    print("QwenOps Report Validator 已加载")

