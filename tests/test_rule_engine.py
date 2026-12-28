from app.rules.rule_engine import analyze_system


def make_system_info(cpu, memory, disk, swap):
    return {
        "cpu": {"usage_percent": cpu},
        "memory": {"usage_percent": memory},
        "disk": {"usage_percent": disk},
        "swap": {"usage_percent": swap}
    }


def test_normal_status():
    data = make_system_info(30, 40, 50, 0)
    result = analyze_system(data)

    assert result["overall_status"] == "normal"


def test_warning_status():
    data = make_system_info(75, 40, 50, 0)
    result = analyze_system(data)

    assert result["overall_status"] == "warning"


def test_critical_status():
    data = make_system_info(95, 40, 50, 0)
    result = analyze_system(data)

    assert result["overall_status"] == "critical"


def test_multiple_warnings():
    data = make_system_info(75, 85, 50, 0)
    result = analyze_system(data)

    assert result["summary"]["warning"] == 2


def test_boundary_values():
    data = make_system_info(85, 90, 90, 80)
    result = analyze_system(data)

    assert result["overall_status"] == "critical"
    assert result["summary"]["critical"] == 4

