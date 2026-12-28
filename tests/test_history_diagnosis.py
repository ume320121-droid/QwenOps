
from app.diagnosis import history_diagnosis


def test_diagnose_with_history_integration(monkeypatch):
    """测试历史诊断流程的完整模块调用链。"""

    events = []

    # 1. 模拟系统资源采集
    system_info = {
        "cpu": {"usage_percent": 10.5},
        "memory": {"usage_percent": 45.2},
        "swap": {"usage_percent": 0.0},
        "disk": {"usage_percent": 30.1},
    }

    def fake_collect_system_info():
        events.append("collect")
        return system_info

    # 2. 模拟 SQLite 保存
    def fake_save_system_metrics(data):
        events.append("save")
        assert data == system_info
        return 123

    # 3. 模拟规则引擎
    rule_result = {
        "overall_status": "normal",
        "checks": [],
    }

    def fake_analyze_system(data):
        events.append("rules")
        assert data == system_info
        return rule_result

    # 4. 模拟历史趋势分析
    trend_result = {
        "cpu": {"sample_count": 2},
        "memory": {"sample_count": 2},
        "swap": {"sample_count": 2},
        "disk": {"sample_count": 2},
    }

    def fake_analyze_all_trends(limit):
        events.append("trends")
        assert limit == 50
        return trend_result

    # 5. 模拟 Qwen 返回报告
    fake_report = """
一、系统总体状态
总体状态：normal

二、当前系统资源分析
CPU 使用率：10.5%
Memory 使用率：45.2%
Swap 使用率：0.0%
Disk 使用率：30.1%
"""

    def fake_ask_qwen(prompt):
        events.append("qwen")
        assert "当前系统采集数据" in prompt
        return fake_report

    # 替换真实函数
    monkeypatch.setattr(
        history_diagnosis,
        "collect_system_info",
        fake_collect_system_info,
    )

    monkeypatch.setattr(
        history_diagnosis,
        "save_system_metrics",
        fake_save_system_metrics,
    )

    monkeypatch.setattr(
        history_diagnosis,
        "analyze_system",
        fake_analyze_system,
    )

    monkeypatch.setattr(
        history_diagnosis,
        "analyze_all_trends",
        fake_analyze_all_trends,
    )

    monkeypatch.setattr(
        history_diagnosis,
        "ask_qwen",
        fake_ask_qwen,
    )

    # 执行完整诊断流程
    result = history_diagnosis.diagnose_with_history()

    # 验证调用顺序
    assert events == [
        "collect",
        "save",
        "rules",
        "trends",
        "qwen",
    ]

    # 验证返回结构
    assert result["report"] == fake_report
    assert "validation" in result

    # 验证报告事实校验结果
    assert result["validation"]["passed"] is True
    assert result["validation"]["failed_checks"] == 0

