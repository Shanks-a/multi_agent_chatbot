"""LLM API 封装：通义千问 DashScope，含流式输出"""
import os
from typing import Any, Generator, Optional

from openai import OpenAI

from config import config
from utils.helpers import setup_logger

logger = setup_logger("llm")

DASHSCOPE_BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")


class LLMClient:

    def __init__(self):
        self._client = OpenAI(api_key=config.api_key, base_url=DASHSCOPE_BASE_URL)

    def update_api_key(self, api_key: str):
        config.api_key = api_key
        self._client = OpenAI(api_key=api_key, base_url=DASHSCOPE_BASE_URL)

    def chat_stream(
        self, messages: list[dict],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> Generator[str, None, None]:
        kwargs: dict[str, Any] = {
            "model": model or config.model,
            "messages": messages,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        if top_p is not None:
            kwargs["top_p"] = top_p

        try:
            response = self._client.chat.completions.create(**kwargs)
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"API 调用失败: {e}")
            yield f"\n\n[错误] API 请求失败: {e}"

    def chat(self, messages: list[dict], model: Optional[str] = None,
             temperature: Optional[float] = None, max_tokens: Optional[int] = None) -> str:
        kwargs: dict[str, Any] = {"model": model or config.model, "messages": messages}
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        try:
            response = self._client.chat.completions.create(**kwargs)
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"API 调用失败: {e}")
            return f"[错误] API 请求失败: {e}"

    def update_config(self, model: Optional[str] = None, temperature: Optional[float] = None,
                      max_tokens: Optional[int] = None, top_p: Optional[float] = None):
        if model:
            config.model = model
        if temperature is not None:
            config.temperature = temperature
        if max_tokens is not None:
            config.max_tokens = max_tokens
        if top_p is not None:
            config.top_p = top_p

    @property
    def current_model(self) -> str:
        return config.model
