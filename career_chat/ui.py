from __future__ import annotations

import gradio as gr

from career_chat.assistant import PersonalCareerAssistant
from career_chat.config import AppConfig


def create_app() -> gr.ChatInterface:
    assistant = PersonalCareerAssistant(AppConfig())

    return gr.ChatInterface(
        fn=assistant.chat,
        title="Career Conversation with Sathish",
        description=(
            "Ask about Sathish’s background, experience, skills, projects, and interests."
        ),
        chatbot=gr.Chatbot(height=500),
    )
