"""配置管理：API Key、模型参数、上下文窗口等"""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    api_key: str = field(default_factory=lambda: os.getenv("DASHSCOPE_API_KEY", ""))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen-plus"))
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.9
    max_history_tokens: int = 4096
    max_history_messages: int = 50
    default_role: str = "assistant"
    app_title: str = "多功能智能对话助手"

    def update(self, **kwargs):
        for k, v in kwargs.items():
            if hasattr(self, k):
                setattr(self, k, v)


config = Config()
