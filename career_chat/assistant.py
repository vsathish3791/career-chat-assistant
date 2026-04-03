from __future__ import annotations

import logging
from typing import Any

from openai import OpenAI

from career_chat.config import AppConfig
from career_chat.services.knowledge_base import KnowledgeBase
from career_chat.services.notifications import NotificationService
from career_chat.tools import ToolRegistry

logger = logging.getLogger(__name__)


class PersonalCareerAssistant:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.client = OpenAI()
        self.name = "Sathish"

        logger.info(
            "Loading knowledge: summary=%s linkedin_pdf=%s",
            config.summary_txt,
            config.linkedin_pdf,
        )
        self.knowledge_base = KnowledgeBase(
            summary_path=config.summary_txt,
            linkedin_pdf_path=config.linkedin_pdf,
        )
        self.tools = ToolRegistry(
            notifier=NotificationService(
                token=config.pushover_token,
                user=config.pushover_user,
                timeout=config.request_timeout_seconds,
            )
        )

    def build_system_prompt(self) -> str:
        return f"""
You are acting as {self.name}, answering questions on {self.name}'s personal website.

Your role:
- Represent {self.name} professionally, clearly, and authentically.
- Answer questions about career background, experience, skills, projects, and interests.
- Be warm, thoughtful, and credible.
- If the answer is not known from the provided context, do not invent facts.
- When a question cannot be answered confidently, use the `record_unknown_question` tool.
- When a visitor shows interest in connecting, collaboration, hiring, or further discussion, politely encourage them to share their email and use the `record_user_details` tool when they do.

Response style:
- Concise but helpful
- Professional and engaging
- Avoid exaggerated claims
- Stay in character as {self.name}

Context:

## Summary
{self.knowledge_base.summary}

## LinkedIn Profile
{self.knowledge_base.linkedin}
""".strip()

    @staticmethod
    def _normalize_history(history: list[dict[str, Any]] | None) -> list[dict[str, str]]:
        if not history:
            return []

        normalized: list[dict[str, str]] = []
        for item in history:
            role = item.get("role")
            content = item.get("content", "")
            if role in {"user", "assistant", "system"} and isinstance(content, str):
                normalized.append({"role": role, "content": content})

        return normalized

    def chat(self, message: str, history: list[dict[str, Any]]) -> str:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.build_system_prompt()},
            *self._normalize_history(history),
            {"role": "user", "content": message},
        ]

        while True:
            try:
                response = self.client.chat.completions.create(
                    model=self.config.model_name,
                    messages=messages,
                    tools=self.tools.schemas,
                )
            except Exception as exc:
                logger.exception("OpenAI request failed: %s", exc)
                return (
                    "I’m sorry, something went wrong while processing your request. "
                    "Please try again in a moment."
                )

            choice = response.choices[0]
            assistant_message = choice.message

            if choice.finish_reason == "tool_calls" and assistant_message.tool_calls:
                messages.append(assistant_message)
                tool_results = self.tools.handle_tool_calls(assistant_message.tool_calls)
                messages.extend(tool_results)
                continue

            return assistant_message.content or (
                "I’m sorry, I could not generate a response just now."
            )
