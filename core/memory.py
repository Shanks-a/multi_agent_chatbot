"""对话上下文管理：手动维护 message list，支持截断与清空"""

import json
from datetime import datetime
from typing import Optional

from config import config
from utils.helpers import estimate_tokens, truncate_messages


class ConversationMemory:

    def __init__(self, max_tokens: Optional[int] = None, max_messages: Optional[int] = None):
        self._messages: list[dict] = []
        self._max_tokens = max_tokens or config.max_history_tokens
        self._max_messages = max_messages or config.max_history_messages

    def add_message(self, role: str, content: str):
        self._messages.append({"role": role, "content": content})
        self._trim()

    def set_system_prompt(self, prompt: str):
        self._messages = [m for m in self._messages if m.get("role") != "system"]
        self._messages.insert(0, {"role": "system", "content": prompt})
        self._trim()

    def get_messages(self) -> list[dict]:
        return self._messages

    def clear(self):
        system_msgs = [m for m in self._messages if m.get("role") == "system"]
        self._messages = system_msgs

    def clear_all(self):
        self._messages = []

    def save_history(self, filepath: str):
        data = {"saved_at": datetime.now().isoformat(), "messages": self._messages}
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_history(self, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._messages = data.get("messages", [])
        self._trim()

    def token_count(self) -> int:
        return sum(estimate_tokens(m.get("content", "")) for m in self._messages)

    def _trim(self):
        if len(self._messages) > self._max_messages:
            system_msgs = [m for m in self._messages if m.get("role") == "system"]
            non_system = [m for m in self._messages if m.get("role") != "system"]
            self._messages = system_msgs + non_system[-self._max_messages:]
        self._messages = truncate_messages(self._messages, self._max_tokens)

    @property
    def is_empty(self) -> bool:
        return len(self._messages) == 0

    def __len__(self) -> int:
        return len(self._messages)

    def __repr__(self) -> str:
        return f"ConversationMemory(messages={len(self._messages)}, tokens={self.token_count()})"
