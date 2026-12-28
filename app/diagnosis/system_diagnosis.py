
import json

from app.tools.system_info import collect_system_info
from app.core.ollama_client import ask_qwen
from app.rules.rule_engine import analyze_system


def build_diagnosis_prompt(system_info: dict, rule_result: dict) -> str:
    """结合真实系统数据和规则引擎结果构建诊断提示词。"""

    system_data = json.dumps(
        system_info,
        ensure_ascii=False,
        indent=2
    )

    rule_data = json.dumps(
        rule_result,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
你是一名专业的 Linux 系统运维工程师。

请根据 Python 程序真实采集的系统数据和规则引擎检测结果，
生成一份严谨的系统健康检查报告。

【重要约束】

1. 数据来自 WSL2 Ubuntu，不代表整个 Windows 主机。
2. Python 规则引擎的检测结果是本次阈值判断的依据。
3. 不得擅自修改规则引擎给出的指标状态和总体状态。
4. 必须区分实际采集到的事实与推测。
5. 当前指标只能反映采样时的状态，不能据此判断长期运行趋势。
6. 没有采集日志、进程等信息时，不得声称已经检查这些内容。
7. Swap 使用率不能单独证明当前存在内存压力，需要结合内存数据判断。
8. 如果没有明显异常，应明确说明当前采样结果正常。
9. 不要编造数据，不要执行系统命令。
10. 不要建议未经确认的破坏性操作。

【一、系统原始采集数据】

{system_data}

【二、Python 规则引擎检测结果】

{rule_data}

【三、诊断任务】

请按照以下结构生成报告：

一、系统总体状态
- 引用规则引擎给出的 overall_status。
- 说明正常、警告和严重指标的数量。

二、CPU 分析
- 分析 CPU 使用率和逻辑核心数。
- 说明是否触发规则阈值。

三、内存分析
- 分析内存总量、已使用量和可用量。
- 说明是否触发规则阈值。

四、Swap 分析
- 分析 Swap 总量、使用量和使用率。
- 说明是否触发规则阈值。
- 不要仅凭 Swap 使用率推断当前内存压力。

五、磁盘分析
- 分析根目录空间使用情况。
- 注意：WSL 虚拟文件系统容量不等同于物理 SSD 容量。

六、异常证据与可能原因
- 列出实际检测到的异常。
- 没有异常时明确说明。
- 推测必须标注为可能原因，不能当作事实。

七、运维建议
- 根据实际检测结果提出有针对性的建议。
- 不要对正常指标提出不必要的优化操作。

八、总结
- 总结本次采样结果。
- 明确说明单次采样不能证明系统长期健康。

【输出要求】
- 使用中文。
- 按模块组织报告。
- 保留实际指标数值。
- 规则引擎结果与 AI 分析必须保持一致。
- 不要编造未采集的信息。
"""

    return prompt


def diagnose_system():
    """采集系统信息、执行规则检测并调用 Qwen 进行分析。"""

    print("\n========== QwenOps 智能运维诊断 ==========\n")

    print("[1/4] 正在采集 Linux 系统信息...")

    system_info = collect_system_info()

    print("[2/4] 系统信息采集完成。")

    print(json.dumps(
        system_info,
        ensure_ascii=False,
        indent=2
    ))

    print("\n[3/4] 正在执行 Python 规则引擎...")

    rule_result = analyze_system(system_info)

    print("\n========== 规则引擎检测结果 ==========\n")

    print(json.dumps(
        rule_result,
        ensure_ascii=False,
        indent=2
    ))

    print("\n[4/4] 正在提交 Qwen 进行智能分析...\n")

    prompt = build_diagnosis_prompt(system_info, rule_result)

    ask_qwen(prompt)


if __name__ == "__main__":
    diagnose_system()

