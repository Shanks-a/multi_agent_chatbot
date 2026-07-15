# 多功能智能对话助手 — 项目计划

## 项目概述

基于 Python + OpenAI/通义千问 API + Gradio 的多轮对话助手，支持角色切换、Prompt 工程、流式输出。

## 项目结构

```
multi_agent_chatbot/
├── AGENTS.md              # 项目计划
├── environment.yaml       # Conda 环境配置
├── config.py              # 配置管理（API Key、模型参数等）
├── app.py                 # 主入口，Gradio 启动
├── core/
│   ├── __init__.py
│   ├── memory.py          # 对话上下文管理
│   ├── roles.py           # 角色定义与映射
│   └── llm.py             # LLM API 封装（流式输出）
├── prompts/
│   ├── __init__.py
│   ├── templates.py       # Prompt 模板（CoT、Few-Shot、格式约束）
│   └── roles.py           # 各角色专属系统 Prompt
└── utils/
    ├── __init__.py
    └── helpers.py         # 工具函数
```

## 实现步骤

1. **配置与环境** — `config.py` + `environment.yaml`，管理 API Key、模型选择、温度参数
2. **Prompt 模板层** — `prompts/templates.py` + `prompts/roles.py`，定义 CoT、Few-Shot、角色 Prompt
3. **对话记忆** — `core/memory.py`，手动管理上下文窗口，支持清空与历史保存
4. **LLM 封装** — `core/llm.py`，支持流式输出，兼容 OpenAI / 通义千问协议
5. **角色管理** — `core/roles.py`，角色切换逻辑
6. **工具函数** — `utils/helpers.py`，日志、格式转换等
7. **Gradio 界面** — `app.py`，聊天界面、角色选择、参数调节、清空/保存按钮

## 依赖管理

使用 Conda 管理环境，`environment.yaml` 定义依赖。

## 设计决策

- 上下文管理：手动维护 message list，按 token 数截断，不使用第三方库
- API 兼容：设计抽象层同时支持 OpenAI 和通义千问（DashScope SDK）
- Prompt 模板：jinja2 风格字符串模板，便于扩展
- 角色 Prompt 与通用模板分离，便于新增角色
