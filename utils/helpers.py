"""工具函数：Token估算、消息截断、日志格式化"""

import logging
from datetime import datetime


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return len(text) // 2 + 1


def truncate_messages(messages: list[dict], max_tokens: int) -> list[dict]:
    if not messages:
        return []
    system_msgs = [m for m in messages if m.get("role") == "system"]
    non_system = [m for m in messages if m.get("role") != "system"]
    system_tokens = sum(estimate_tokens(m.get("content", "")) for m in system_msgs)
    budget = max_tokens - system_tokens
    kept = []
    used = 0
    for m in reversed(non_system):
        tokens = estimate_tokens(m.get("content", ""))
        if used + tokens > budget:
            break
        kept.append(m)
        used += tokens
    return system_msgs + list(reversed(kept))


def format_log(role: str, content: str, max_len: int = 80) -> str:
    truncated = content[:max_len].replace("\n", " ")
    return f"[{datetime.now().strftime('%H:%M:%S')}] {role}: {truncated}..."


def setup_logger(name: str = "chatbot") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
