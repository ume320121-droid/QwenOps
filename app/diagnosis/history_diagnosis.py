
import json

from app.tools.system_info import collect_system_info
from app.storage.metrics_repository import save_system_metrics
from app.rules.rule_engine import analyze_system
from app.analysis.trend_analyzer import analyze_all_trends
from app.core.ollama_client import ask_qwen
from app.diagnosis.report_validator import validate_report

def build_history_diagnosis_prompt(
    system_info: dict,
    rule_result: dict,
    trend_result: dict,
) -> str:
    """
    组合当前系统数据、规则检测结果和历史趋势，
    构建历史感知型 AI 诊断提示词。
    """

    system_data = json.dumps(
        system_info,
        ensure_ascii=False,
        indent=2,
    )

    rule_data = json.dumps(
        rule_result,
        ensure_ascii=False,
        indent=2,
    )

    trend_data = json.dumps(
        trend_result,
        ensure_ascii=False,
        indent=2,
    )

    prompt = f"""
你是一名专业的 Linux 系统运维工程师，
负责分析系统当前状态和历史资源变化。

请严格根据以下三类真实数据生成综合运维诊断报告。

【重要约束】

1. 数据来自 WSL2 Ubuntu，不代表整个 Windows 主机。
2. 规则引擎的检测结果是当前指标阈值判断的唯一依据。
3. 不得擅自修改规则引擎的指标状态和 overall_status。
4. 必须区分当前采样事实、历史变化和可能原因。
5. 历史趋势只能反映已有采样窗口，不能直接证明未来趋势。
6. 样本数量不足时，必须明确说明数据不足。
7. R² 代表当前样本的线性拟合程度，不代表预测准确率。
8. 不得仅凭较高的回归斜率或 R² 就断言系统存在故障。
9. 趋势分析中的 trend 是根据首末值变化判断的；
   regression_slope_per_hour 是最小二乘线性回归斜率。
   两者含义不同，不得混淆。
10. regression_slope_per_hour 和 change_per_hour 的单位
    均为百分点/小时。
11. 没有采集日志、进程、网络等信息时，
    不得声称已经检查这些内容。
11. 历史分析的时间跨度必须直接引用 Python 提供的
    elapsed_duration 字段，不得自行换算或重新计算。
12. elapsed_seconds、elapsed_minutes、elapsed_hours
    和 elapsed_duration 是同一时间跨度的不同表示，
    不得将分钟误认为小时。
13. 如果四个指标的时间窗口相同，应统一描述，
    不要编造不同的分析时间跨度。
14. Swap 使用率不能单独证明存在内存压力。
15. WSL 虚拟文件系统容量不等同于物理 SSD 容量。
16. 不得编造数据，不要执行系统命令。
17. 不要建议未经确认的破坏性操作。

【一、当前系统采集数据】

{system_data}

【二、Python 规则引擎检测结果】

{rule_data}

【三、历史指标趋势分析结果】

{trend_data}

【四、综合诊断任务】

请按照以下结构生成报告：

一、系统总体状态
- 引用规则引擎的 overall_status。
- 说明 normal、warning、critical 的数量。
- 说明当前采样时间。

二、当前系统资源分析
- 分析 CPU、内存、Swap 和磁盘。
- 引用实际采集数值。
- 说明是否触发规则阈值。

三、历史资源变化分析
- 分别分析 CPU、内存、Swap 和磁盘。
- 说明采样数量和分析时间跨度。
- 分析首末值变化及每小时变化率。
- 分析线性回归斜率和 R²。
- 对样本不足的指标明确说明数据不足。

四、潜在风险识别
- 结合当前规则检测和历史趋势识别潜在风险。
- 区分已经检测到的异常与可能出现的风险。
- 不得将短期波动直接描述为持续性故障。

五、异常证据与可能原因
- 列出有数据支持的异常证据。
- 推测必须明确标注为可能原因。
- 没有异常证据时明确说明。

六、运维建议
- 根据当前状态和历史趋势提出建议。
- 对正常指标不提出不必要的优化操作。
- 优先提出可验证、低风险的建议。

七、总结
- 总结当前系统状态。
- 总结历史数据反映的变化。
- 明确说明历史样本的时间范围和局限性。

【输出要求】

- 使用中文。
- 使用清晰的标题和分段。
- 保留真实指标数值。
- 规则引擎结果与 AI 分析必须一致。
- 不得编造未采集的信息。
- 不要把相关性描述成因果关系。
"""

    return prompt


def diagnose_with_history(history_limit: int = 50):
    """
    执行一次历史感知型 AI 综合诊断。

    执行顺序：
    1. 采集当前系统信息
    2. 保存当前采样到 SQLite
    3. 执行规则引擎
    4. 分析历史趋势
    5. 调用 Qwen 生成综合报告
    """

    if (
        not isinstance(history_limit, int)
        or isinstance(history_limit, bool)
        or history_limit <= 0
    ):
        raise ValueError("history_limit 必须是正整数")

    print("\n========== QwenOps 历史感知型 AI 诊断 ==========\n")

    print("[1/5] 正在采集当前系统资源...")

    system_info = collect_system_info()

    print("[2/5] 正在保存当前采样数据...")

    record_id = save_system_metrics(system_info)

    print(f"[保存成功] SQLite 记录 ID：{record_id}")

    print("[3/5] 正在执行规则引擎...")

    rule_result = analyze_system(system_info)

    print("\n========== 当前规则检测结果 ==========\n")

    print(
        json.dumps(
            rule_result,
            ensure_ascii=False,
            indent=2,
        )
    )

    print("[4/5] 正在分析历史指标趋势...")

    trend_result = analyze_all_trends(limit=history_limit)

    print("\n========== 历史趋势分析结果 ==========\n")

    print(
        json.dumps(
            trend_result,
            ensure_ascii=False,
            indent=2,
        )
    )

    print("[5/5] 正在提交 Qwen 生成综合诊断报告...\n")

    prompt = build_history_diagnosis_prompt(
        system_info,
        rule_result,
        trend_result,
    )

    # 调用 Qwen 生成诊断报告
    report = ask_qwen(prompt)

    # 检查模型是否成功返回有效报告
    if not isinstance(report, str) or not report.strip():
        raise RuntimeError(
            "Qwen 未能生成有效的诊断报告，请检查 Ollama 服务和模型状态。"
        )

    print("\n========== Python 事实校验 ==========\n")

    # 执行报告校验
    validation_result = validate_report(
        report=report,
        system_info=system_info,
        rule_result=rule_result,
        trend_result=trend_result,
    )

    print(
        json.dumps(
            validation_result,
            ensure_ascii=False,
            indent=2,
        )
    )

    if validation_result["passed"]:
        print("\n[校验结果] 未发现自动检查能够识别的硬性错误。")
    else:
        print("\n[校验结果] 发现问题，请检查上述失败项目。")

    return {
        "report": report,
        "validation": validation_result,
    }

if __name__ == "__main__":
    diagnose_with_history()

