# QwenOps

**QwenOps — A Lightweight AI-powered Operations Platform**

QwenOps 是一个基于 Python、Vue 3 和本地大语言模型构建的轻量级 AIOps 平台，面向 Linux 系统运维场景，提供系统资源监控、历史趋势分析、规则判断和 AI 辅助故障诊断能力。

项目使用 Ollama 运行本地 Qwen 模型，探索传统监控分析与大语言模型相结合的运维诊断方式。

## 核心功能

- **系统监控**：采集 CPU、内存、Swap、磁盘等系统资源指标。
- **持续采集**：独立 Collector 后台进程，支持周期性采集和单实例保护。
- **数据存储**：使用 SQLite 持久化监控数据。
- **规则引擎**：基于资源使用率阈值识别系统风险。
- **趋势分析**：分析历史指标变化、统计特征和趋势。
- **AI 诊断**：通过 Ollama 调用本地 Qwen 模型，生成系统诊断报告。
- **报告校验**：对 AI 输出进行基础事实检查。
- **Web 可视化**：提供 Dashboard、历史趋势和 Collector 状态展示。

历史趋势页面支持最近30分钟、1小时、6小时和24小时的数据查询。

## 技术栈

| 类别 | 技术 |
|---|---|
| 后端 | Python、FastAPI |
| 前端 | Vue 3、TypeScript、Vite |
| UI | Element Plus |
| 图表 | ECharts |
| 数据库 | SQLite |
| 系统采集 | psutil |
| AI 推理 | Ollama、Qwen |
| 测试 | pytest |
| 版本管理 | Git |

## 系统架构

```text
          Vue 3 Web
              |
              v
          FastAPI
              |
       +------+------+
       |      |      |
       v      v      v
     指标    历史    AI诊断
     查询    分析      |
       |      |       v
       +------+    Ollama
          |          |
          v          v
        SQLite     Qwen

          ^
          |
       Collector
          |
          v
       psutil
          |
          v
       Linux
```

Collector 独立运行，负责周期性采集系统指标；FastAPI 提供数据查询和诊断接口；Vue 前端负责监控数据展示。

基础监控与 AI 推理解耦，AI 服务不可用时不影响基础指标采集和历史数据查询。

## 快速启动

### 环境要求

- Python 3.12+
- Node.js 和 npm
- Ollama
- 已下载并配置的 Qwen 模型

### 1. 获取项目

```bash
git clone https://github.com/ume320121-droid/QwenOps.git
cd QwenOps
```

### 2. 安装后端依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

根据项目配置文件设置 Ollama 服务地址和模型参数。

### 3. 启动 Collector

```bash
python -m app.collector.scheduler --interval 10
```

### 4. 启动后端

```bash
uvicorn app.api.main:app --host 0.0.0.0 --port 8000
```

API 文档：

`http://localhost:8000/docs`

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

根据 Vite 输出的地址访问 Web 页面。

## 自动化测试

后端测试：

```bash
pytest -q
```

前端类型检查：

```bash
cd frontend
npm run type-check
```

前端生产构建：

```bash
npm run build
```

## 项目状态

当前已实现 Linux 系统资源采集、SQLite 数据持久化、规则引擎、历史趋势分析、基础 AI 诊断 API 和 Vue Web 监控页面。

后续将继续完善告警管理、MySQL 运维监控、运维知识增强和容器化部署等能力。

## License

待确定。
