"""Prompt 模板：CoT 思维链、Few-Shot 示例、输出格式约束"""


class PromptTemplate:

    @staticmethod
    def chain_of_thought(instruction: str, question: str) -> str:
        return f"""{instruction}

请逐步思考，按以下格式输出：

思考过程：
1. 首先分析问题...
2. 然后...
3. 最后...

最终答案：
"""

    @staticmethod
    def few_shot(instruction: str, examples: list[tuple[str, str]], question: str) -> str:
        parts = [instruction, ""]
        for i, (q, a) in enumerate(examples, 1):
            parts.append(f"示例 {i}：")
            parts.append(f"用户：{q}")
            parts.append(f"助手：{a}")
            parts.append("")
        parts.append("现在请回答：")
        parts.append(f"用户：{question}")
        parts.append("助手：")
        return "\n".join(parts)

    @staticmethod
    def format_constrained(instruction: str, output_format: str, question: str) -> str:
        return f"""{instruction}

请严格按照以下格式输出：

{output_format}

问题：{question}

注意：只输出指定格式的内容，不要添加额外说明。
"""

    @staticmethod
    def role_system(role_name: str, role_prompt: str) -> str:
        return f"""你现在是一名{role_name}。

{role_prompt}

请以{role_name}的身份与用户对话，保持角色一致性。
"""


def apply_template(template_name: str, **kwargs) -> str:
    t = PromptTemplate()
    template_map = {
        "cot": t.chain_of_thought,
        "few_shot": t.few_shot,
        "format": t.format_constrained,
    }
    if template_name not in template_map:
        raise ValueError(f"未知模板: {template_name}")
    return template_map[template_name](**kwargs)
