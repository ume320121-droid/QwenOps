# QwenOps

**QwenOps** 是一个基于本地大语言模型的 AI 运维辅助诊断平台，旨在结合系统监控、历史趋势分析、运维规则和 AI 推理，为运维人员提供辅助诊断与分析建议。

## 项目目标

探索运维知识增强与受控工具调用在轻量级本地大模型故障诊断中的应用，提高 AI 运维诊断的可靠性和可解释性。

## 当前功能

- Linux/WSL 系统资源采集
- 基于阈值的规则引擎
- Ollama 本地模型调用
- AI 系统诊断报告生成
- SQLite 历史监控数据存储
- CPU、内存、Swap、磁盘趋势分析
- 线性回归趋势分析
- AI 诊断报告事实校验
- pytest 自动化测试

## 技术栈

| 模块 | 技术 |
|---|---|
| 编程语言 | Python 3.12 |
| 本地 AI | Ollama + Qwen |
| 系统监控 | psutil |
| 数据存储 | SQLite |
| 测试 | pytest |
| Web 后端（规划中） | FastAPI |
| Web 前端（规划中） | Vue 3 + TypeScript |
| 可视化（规划中） | ECharts |

## 项目结构

```text
QwenOps/
├── app/
│   ├── analysis/       # 历史趋势分析
│   ├── api/            # Web API
│   ├── collector/     # 周期数据采集
│   ├── core/           # Ollama 客户端
│   ├── diagnosis/      # AI 诊断与报告校验
│   ├── rules/          # 规则引擎
│   ├── skills/         # 运维知识与 Skills
│   ├── storage/        # SQLite 数据存储
│   └── tools/          # 系统信息采集工具
├── data/               # 本地运行数据，不提交 Git
├── docs/               # 项目文档
├── experiments/        # 实验记录
├── scripts/            # 自动化脚本
├── tests/              # 自动化测试
├── requirements.txt
├── pytest.ini
└── README.md
```

## 环境要求

- Linux / WSL2 Ubuntu
- Python 3.12
- Ollama
- 已下载并运行 Qwen 模型

## 安装

```bash
git clone <repository-url>
cd QwenOps

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

## 运行测试

```bash
pytest -v
```

## 项目开发路线

- [x] 系统资源采集
- [x] 规则引擎
- [x] 本地 AI 诊断
- [x] 历史数据存储
- [x] 趋势分析
- [x] 报告事实校验
- [ ] FastAPI 后端
- [ ] Vue 3 Web 前端
- [ ] MySQL 运维诊断
- [ ] 运维 Skills 知识增强
- [ ] 受控工具调用
- [ ] Docker 部署与监控集成
- [ ] 诊断对比实验

## 项目状态

当前处于基础诊断能力完成、Web 运维平台开发准备阶段。
