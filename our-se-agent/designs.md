# Amicus Agent Design Document

## 项目概述
Amicus 是一个基于 ReAct 架构的智能代理，能够解析指令文档并执行相应的 bash 命令。

## 核心功能
- 解析 Markdown 格式的指令文档
- 基于 ReAct 模式的推理和行动循环
- 自动生成并执行 bash 命令
- 可配置的系统提示和参数

## 技术架构

### 安装方式
```bash
pip install -e .
```

### CLI 接口
基于 Typer 框架构建命令行接口：
```bash
amicus instruction.md
```

### 核心组件

#### 1. ReAct Agent (`agent.py`)
**Agent Class 结构：**
- `Agent` 类包含主要逻辑
- `agent.run()` 接口作为主要入口点
- 循环结构持续执行直到收到 `<finished>` 信号

**核心流程：**
- **思考（Think）**: 在 `<thought></thought>` 标签中分析当前状态和目标
- **行动（Act）**: 在 `<action></action>` 标签中生成单个 bash 命令
- **观察（Observe）**: 执行命令并处理 `subprocess.run` 结果
- **解析（Parse）**: 使用 util function 解析 LLM 输出的标签内容

**终止条件：** Agent 输出 `<finished>` 标记

#### 2. 配置管理
`config.toml` 文件包含：
```toml
[agent]
system_prompt = "You are Amicus, an intelligent assistant..."
model = "gpt-4"
max_iterations = 10

[execution]
timeout = 30

[logging]
trace_file = "./last_run_trace.json"
```

## 工作流程
1. 读 instruction.md
2. 调 `agent.run()`
3. **Loop:**
   - LLM 生成响应（包含 `<thought></thought>` 和 `<action></action>` 标签）
   - 使用 util function 解析 `<action>` 标签中的单个 bash 命令
   - 通过 `subprocess.run` 执行命令
   - 将执行结果反馈给 Agent
   - 重复直到 Agent 输出 `<finished>` 或达到 `max_iterations`

## 项目结构
```
amicus/
├── pyproject.toml      # 项目配置和依赖
├── config.toml         # Agent配置（system prompt等）
└── amicus/
    ├── __init__.py
    ├── cli.py          # Typer CLI
    ├── agent.py        # Agent类和util functions
    └── utils.py        # 解析bash命令的工具函数
```

## 关键实现细节

### Agent Class 接口
```python
class Agent:
    def __init__(self, config_path: str):
        # 从config.toml加载system prompt等配置
        
    def run(self, instruction_file: str) -> bool:
        # 主循环：读取指令 -> ReAct循环 -> 直到<finished>
        
def parse_bash_command(llm_output: str) -> str:
    # 解析LLM输出，提取<action></action>标签中的单个bash命令
```

## 技术细节

### LLM 集成
- 使用 OpenAI API（需要设置 `OPENAI_API_KEY` 环境变量）
- Agent 输出格式：`<thought></thought>` 和 `<action></action>` 标签
- 每次只能输出一个 bash 命令在 `<action>` 标签中
- 执行失败时也将错误结果返回给 Agent 继续处理
- 达到 `max_iterations` 后直接中止执行

### 日志记录
- 记录完整的 Agent 对话历史到 JSON 文件
- 默认路径：`./last_run_trace.json`
- 格式：chat history 的 dict 结构