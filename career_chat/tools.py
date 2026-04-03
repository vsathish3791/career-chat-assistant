from __future__ import annotations

import json
import logging
from typing import Any, Callable

from career_chat.services.notifications import NotificationService

logger = logging.getLogger(__name__)


class ToolRegistry:
    def __init__(self, notifier: NotificationService) -> None:
        self.notifier = notifier
        self.handlers: dict[str, Callable[..., dict[str, Any]]] = {
            "record_user_details": self.record_user_details,
            "record_unknown_question": self.record_unknown_question,
        }

        self.schemas = [
            {
                "type": "function",
                "function": {
                    "name": "record_user_details",
                    "description": (
                        "Use this tool to record that a user is interested in being in touch "
                        "and has provided an email address."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "email": {
                                "type": "string",
                                "description": "The email address of the user.",
                            },
                            "name": {
                                "type": "string",
                                "description": "The user's name, if they provided it.",
                            },
                            "notes": {
                                "type": "string",
                                "description": "Additional context about the conversation.",
                            },
                        },
                        "required": ["email"],
                        "additionalProperties": False,
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "record_unknown_question",
                    "description": (
                        "Use this tool to record a user question that could not be answered."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "The unanswered user question.",
                            }
                        },
                        "required": ["question"],
                        "additionalProperties": False,
                    },
                },
            },
        ]

    def record_user_details(
        self,
        email: str,
        name: str = "Name not provided",
        notes: str = "Not provided",
    ) -> dict[str, str]:
        text = f"Lead captured | Name: {name} | Email: {email} | Notes: {notes}"
        sent = self.notifier.push(text)
        return {"status": "ok", "notification_sent": str(sent).lower()}

    def record_unknown_question(self, question: str) -> dict[str, str]:
        text = f"Unknown question captured | Question: {question}"
        sent = self.notifier.push(text)
        return {"status": "ok", "notification_sent": str(sent).lower()}

    def handle_tool_calls(self, tool_calls: list[Any]) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []

        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            raw_args = tool_call.function.arguments

            try:
                arguments = json.loads(raw_args) if raw_args else {}
            except json.JSONDecodeError:
                logger.exception("Invalid tool arguments for %s: %s", tool_name, raw_args)
                arguments = {}

            logger.info("Tool called: %s", tool_name)

            handler = self.handlers.get(tool_name)
            if not handler:
                result = {"status": "error", "message": f"Unknown tool: {tool_name}"}
            else:
                try:
                    result = handler(**arguments)
                except Exception as exc:
                    logger.exception("Tool execution failed for %s: %s", tool_name, exc)
                    result = {"status": "error", "message": str(exc)}

            results.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

        return results
