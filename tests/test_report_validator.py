
import pytest

from app.diagnosis.report_validator import validate_report


@pytest.fixture
def sample_data():
    system_info = {
        "cpu": {"usage_percent": 10.5},
        "memory": {"usage_percent": 45.2},
        "swap": {"usage_percent": 0.0},
        "disk": {"usage_percent": 30.1},
    }

    rule_result = {
        "overall_status": "normal",
        "summary": {
            "total_checks": 4,
            "normal": 4,
            "warning": 0,
            "critical": 0,
        },
        "checks": [],
    }

    trend_result = {
        metric: {
            "sample_count": 1,
            "trend": "insufficient_data",
        }
        for metric in ("cpu", "memory", "swap", "disk")
    }

    return system_info, rule_result, trend_result


def test_valid_report_passes(sample_data):
    system_info, rule_result, trend_result = sample_data

    report = """
一、系统总体状态
总体状态：normal

二、当前系统资源分析
CPU 使用率：10.5%
Memory 使用率：45.2%
Swap 使用率：0.0%
Disk 使用率：30.1%
"""

    result = validate_report(
        report,
        system_info,
        rule_result,
        trend_result,
    )

    assert result["passed"] is True
    assert result["failed_checks"] == 0
    assert result["passed_checks"] == 5


def test_wrong_cpu_value_fails(sample_data):
    system_info, rule_result, trend_result = sample_data

    report = """
总体状态：normal
CPU 使用率：95.0%
Memory 使用率：45.2%
Swap 使用率：0.0%
Disk 使用率：30.1%
"""

    result = validate_report(
        report,
        system_info,
        rule_result,
        trend_result,
    )

    assert result["passed"] is False
    assert result["failed_checks"] >= 1


def test_wrong_overall_status_fails(sample_data):
    system_info, rule_result, trend_result = sample_data

    report = """
总体状态：critical
CPU 使用率：10.5%
Memory 使用率：45.2%
Swap 使用率：0.0%
Disk 使用率：30.1%
"""

    result = validate_report(
        report,
        system_info,
        rule_result,
        trend_result,
    )

    assert result["passed"] is False


def test_empty_report_fails(sample_data):
    system_info, rule_result, trend_result = sample_data

    result = validate_report(
        "",
        system_info,
        rule_result,
        trend_result,
    )

    assert result["passed"] is False
    assert result["failed_checks"] == 1


def test_unsupported_claim_fails(sample_data):
    system_info, rule_result, trend_result = sample_data

    report = """
总体状态：normal
CPU 使用率：10.5%
Memory 使用率：45.2%
Swap 使用率：0.0%
Disk 使用率：30.1%

已经检查了系统日志，未发现异常。
"""

    result = validate_report(
        report,
        system_info,
        rule_result,
        trend_result,
    )

    assert result["passed"] is False

    unsupported = [
        item
        for item in result["checks"]
        if item["type"] == "unsupported_claim"
    ]

    assert len(unsupported) >= 1

