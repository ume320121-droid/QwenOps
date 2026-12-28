
from app.storage.metrics_repository import get_metric_history
from datetime import datetime
import math

SUPPORTED_METRICS = ("cpu", "memory", "swap", "disk")


def calculate_linear_regression(history):
    """
    使用最小二乘法计算历史指标的线性回归斜率。

    x：相对第一条采样记录的时间（秒）
    y：指标使用率（百分比）

    返回：
        slope_per_hour: 每小时变化百分点
        r_squared: 决定系数
    """

    if len(history) < 2:
        return None, None

    from datetime import datetime

    timestamps = [
        datetime.fromisoformat(item["timestamp"])
        for item in history
    ]

    x = [
        (timestamp - timestamps[0]).total_seconds()
        for timestamp in timestamps
    ]

    y = [
        float(item["value"])
        for item in history
    ]

    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)

    denominator = sum(
        (value - mean_x) ** 2
        for value in x
    )

    if denominator == 0:
        return None, None

    numerator = sum(
        (x[i] - mean_x) * (y[i] - mean_y)
        for i in range(len(x))
    )

    slope_per_second = numerator / denominator

    slope_per_hour = slope_per_second * 3600

    predicted = [
        mean_y + slope_per_second * (value - mean_x)
        for value in x
    ]

    ss_res = sum(
        (y[i] - predicted[i]) ** 2
        for i in range(len(y))
    )

    ss_tot = sum(
        (value - mean_y) ** 2
        for value in y
    )

    if ss_tot == 0:
        r_squared = 1.0
    else:
        r_squared = 1 - ss_res / ss_tot

    return slope_per_hour, r_squared


def analyze_metric_trend(
    metric: str,
    limit: int = 50,
    stable_threshold: float = 1.0,
) -> dict:
    """
    分析指定系统指标的历史变化。

    返回平均值、最大值、最小值、首末值及变化方向。

    stable_threshold:
        首末值变化绝对值小于该值时，判定为基本稳定。
    """

    if metric not in SUPPORTED_METRICS:
        raise ValueError(
            f"不支持的指标，可选：{', '.join(SUPPORTED_METRICS)}"
        )

    if (
        not isinstance(stable_threshold, (int, float))
        or isinstance(stable_threshold, bool)
        or stable_threshold < 0
    ):
        raise ValueError("stable_threshold 必须是非负数")

    history = get_metric_history(metric, limit)
    regression_slope, r_squared = calculate_linear_regression(history)
    if not history:
        return {
            "metric": metric,
            "sample_count": 0,
            "trend": "insufficient_data",
            "message": "没有可用于分析的历史数据",
            "regression_slope_per_hour": (
                round(regression_slope, 4)
                if regression_slope is not None
                else None
            ),
            "r_squared": (
                round(r_squared, 4)
                if r_squared is not None
                else None
            ),
        }

    values = [float(item["value"]) for item in history]
    
    first_value = values[0]
    latest_value = values[-1]
    change = latest_value - first_value

    first_time = datetime.fromisoformat(
        history[0]["timestamp"]
    )   

    latest_time = datetime.fromisoformat(
        history[-1]["timestamp"]
    )

    elapsed_seconds = (
        latest_time - first_time
    ).total_seconds()
    
    elapsed_minutes = elapsed_seconds / 60

    elapsed_hours = elapsed_seconds / 3600

    elapsed_duration = (
        f"{int(elapsed_seconds // 3600)}小时"
        f"{int((elapsed_seconds % 3600) // 60)}分钟"
        f"{int(elapsed_seconds % 60)}秒"
    )
    if elapsed_seconds > 0 and len(values) >= 2:
        change_per_hour = change / (elapsed_seconds / 3600)
    else:
        change_per_hour = None

    if len(values) < 2:
        trend = "insufficient_data"
    elif change > stable_threshold:
        trend = "increasing"
    elif change < -stable_threshold:
        trend = "decreasing"
    else:
        trend = "stable"

    return {
        "metric": metric,
        "sample_count": len(values),
        "first_timestamp": history[0]["timestamp"],
        "latest_timestamp": history[-1]["timestamp"],
        "first_value": first_value,
        "latest_value": latest_value,
        "min_value": min(values),
        "max_value": max(values),
        "average_value": round(sum(values) / len(values), 2),
        "change": round(change, 2),
        "trend": trend,
        "elapsed_seconds": round(elapsed_seconds, 2),
        "elapsed_minutes": round(elapsed_minutes, 2),
        "elapsed_hours": round(elapsed_hours, 4),
        "elapsed_duration": elapsed_duration,
        "change_per_hour": (round(change_per_hour, 4)
        if change_per_hour is not None
        else None
        ),
        "regression_slope_per_hour": (
            round(regression_slope, 4)
            if regression_slope is not None
            else None
        ),
        "r_squared": (
            round(r_squared, 4)
            if r_squared is not None
            else None
        ),
    }


def analyze_all_trends(limit: int = 50) -> dict:
    """
    分析所有支持的系统指标。
    """

    return {
        metric: analyze_metric_trend(metric, limit)
        for metric in SUPPORTED_METRICS
    }


if __name__ == "__main__":
    import json

    result = analyze_all_trends()

    print("QwenOps 历史趋势分析")
    print(json.dumps(result, ensure_ascii=False, indent=4))

