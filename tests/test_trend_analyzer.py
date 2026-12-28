
import pytest

from app.analysis.trend_analyzer import (
    analyze_metric_trend,
    calculate_linear_regression,
)


@pytest.fixture
def mock_history(monkeypatch):
    import app.analysis.trend_analyzer as analyzer

    def fake_get_metric_history(metric, limit):
        return [
            {"timestamp": "2026-12-28T10:00:00", "value": 20.0},
            {"timestamp": "2026-12-28T10:01:00", "value": 25.0},
            {"timestamp": "2026-12-28T10:02:00", "value": 30.0},
        ]

    monkeypatch.setattr(
        analyzer,
        "get_metric_history",
        fake_get_metric_history
    )


# =========================
# 原有趋势分析测试
# =========================

def test_increasing_trend(mock_history):
    result = analyze_metric_trend("cpu")

    assert result["trend"] == "increasing"
    assert result["first_value"] == 20.0
    assert result["latest_value"] == 30.0
    assert result["change"] == 10.0


def test_decreasing_trend(monkeypatch):
    import app.analysis.trend_analyzer as analyzer

    monkeypatch.setattr(
        analyzer,
        "get_metric_history",
        lambda metric, limit: [
            {"timestamp": "2026-12-28T10:00:00", "value": 40.0},
            {"timestamp": "2026-12-28T10:01:00", "value": 30.0},
        ]
    )

    result = analyze_metric_trend("memory")

    assert result["trend"] == "decreasing"
    assert result["change"] == -10.0


def test_stable_trend(monkeypatch):
    import app.analysis.trend_analyzer as analyzer

    monkeypatch.setattr(
        analyzer,
        "get_metric_history",
        lambda metric, limit: [
            {"timestamp": "2026-12-28T10:00:00", "value": 20.0},
            {"timestamp": "2026-12-28T10:01:00", "value": 20.5},
        ]
    )

    result = analyze_metric_trend("cpu")

    assert result["trend"] == "stable"


def test_insufficient_data(monkeypatch):
    import app.analysis.trend_analyzer as analyzer

    monkeypatch.setattr(
        analyzer,
        "get_metric_history",
        lambda metric, limit: [
            {"timestamp": "2026-12-28T10:00:00", "value": 20.0},
        ]
    )

    result = analyze_metric_trend("cpu")

    assert result["trend"] == "insufficient_data"
    assert result["regression_slope_per_hour"] is None
    assert result["r_squared"] is None


def test_invalid_metric():
    with pytest.raises(ValueError):
        analyze_metric_trend("network")


# =========================
# 新增线性回归测试
# =========================

def test_linear_regression_increasing():
    history = [
        {"timestamp": "2026-12-28T10:00:00", "value": 10.0},
        {"timestamp": "2026-12-28T10:01:00", "value": 20.0},
        {"timestamp": "2026-12-28T10:02:00", "value": 30.0},
    ]

    slope, r_squared = calculate_linear_regression(history)

    assert slope == pytest.approx(600.0)
    assert r_squared == pytest.approx(1.0)


def test_linear_regression_decreasing():
    history = [
        {"timestamp": "2026-12-28T10:00:00", "value": 30.0},
        {"timestamp": "2026-12-28T10:01:00", "value": 20.0},
        {"timestamp": "2026-12-28T10:02:00", "value": 10.0},
    ]

    slope, r_squared = calculate_linear_regression(history)

    assert slope == pytest.approx(-600.0)
    assert r_squared == pytest.approx(1.0)


def test_linear_regression_constant_values():
    history = [
        {"timestamp": "2026-12-28T10:00:00", "value": 20.0},
        {"timestamp": "2026-12-28T10:01:00", "value": 20.0},
        {"timestamp": "2026-12-28T10:02:00", "value": 20.0},
    ]

    slope, r_squared = calculate_linear_regression(history)

    assert slope == pytest.approx(0.0)
    assert r_squared == pytest.approx(1.0)


def test_linear_regression_duplicate_timestamps():
    history = [
        {"timestamp": "2026-12-28T10:00:00", "value": 20.0},
        {"timestamp": "2026-12-28T10:00:00", "value": 30.0},
    ]

    slope, r_squared = calculate_linear_regression(history)

    assert slope is None
    assert r_squared is None

