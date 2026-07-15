"""主入口：Gradio 界面"""

import os
from datetime import datetime

import gradio as gr
from core.memory import ConversationMemory
from core.roles import RoleManager
from core.llm import LLMClient
from config import config

BASE_DIR = os.path.dirname(__file__)
HISTORY_DIR = os.path.join(BASE_DIR, "history")

memory = ConversationMemory()
role_manager = RoleManager()
llm_client = LLMClient()

default_role = role_manager.switch_role(config.default_role)
memory.set_system_prompt(default_role)


def respond(message: str, history: list, role: str, temperature: float, top_p: float,
            max_tokens: int):
    if not message.strip():
        return "", history

    if role != role_manager.current_role:
        system_prompt = role_manager.switch_role(role)
        memory.clear_all()
        memory.set_system_prompt(system_prompt)

    llm_client.update_config(temperature=temperature, top_p=top_p, max_tokens=int(max_tokens))
    memory.add_message("user", message)
    messages = memory.get_messages()

    full_response = ""
    history = list(history) if history else []
    user_entry = {"role": "user", "content": message}
    assistant_entry = {"role": "assistant", "content": ""}

    for chunk in llm_client.chat_stream(messages):
        full_response += chunk
        assistant_entry["content"] = full_response
        yield "", history + [user_entry, assistant_entry]

    memory.add_message("assistant", full_response)


def clear_chat():
    memory.clear()
    return []


def save_chat():
    os.makedirs(HISTORY_DIR, exist_ok=True)
    filename = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = os.path.join(HISTORY_DIR, filename)
    memory.save_history(path)
    return path, f"✅ 已保存至 `history/{filename}`"


def on_role_change(role: str):
    system_prompt = role_manager.switch_role(role)
    memory.clear_all()
    memory.set_system_prompt(system_prompt)
    desc = role_manager.get_role_description(role)
    return [], f"已切换到【{desc}】，对话已重置。"


def build_ui():
    with gr.Blocks() as demo:
        gr.Markdown(f"# {config.app_title}")

        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(label="对话区域", height=500)
                msg = gr.Textbox(label="输入消息", placeholder="输入你的问题...", lines=2)

                with gr.Row():
                    send_btn = gr.Button("发送", variant="primary")
                    clear_btn = gr.Button("清空对话")
                    save_btn = gr.Button("保存历史")

                status = gr.Markdown("就绪")

            with gr.Column(scale=1):
                role_dd = gr.Dropdown(
                    choices=role_manager.available_roles,
                    value=config.default_role,
                    label="角色选择",
                    interactive=True,
                )
                role_info = gr.Markdown(
                    f"**当前角色**：{role_manager.get_role_description(config.default_role)}"
                )
                temperature_slider = gr.Slider(
                    minimum=0.0, maximum=2.0, value=config.temperature, step=0.1,
                    label="Temperature（温度）",
                )
                top_p_slider = gr.Slider(
                    minimum=0.0, maximum=1.0, value=config.top_p, step=0.05,
                    label="Top-p（核采样）",
                )
                max_tokens_slider = gr.Slider(
                    minimum=64, maximum=4096, value=config.max_tokens, step=64,
                    label="Max Tokens（最大输出长度）",
                )
                gr.Markdown("---")
                # gr.Markdown("**提示**：在 `.env` 中配置 `DASHSCOPE_API_KEY` 后使用。")

        msg.submit(
            respond,
            [msg, chatbot, role_dd, temperature_slider, top_p_slider, max_tokens_slider],
            [msg, chatbot],
        )
        send_btn.click(
            respond,
            [msg, chatbot, role_dd, temperature_slider, top_p_slider, max_tokens_slider],
            [msg, chatbot],
        )
        clear_btn.click(clear_chat, outputs=chatbot)
        save_btn.click(
            save_chat,
            outputs=[gr.Textbox(visible=False), status],
        )
        role_dd.change(on_role_change, inputs=role_dd, outputs=[chatbot, role_info])

    return demo


if __name__ == "__main__":
    demo = build_ui()
    demo.queue()
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False, theme=gr.themes.Soft())
