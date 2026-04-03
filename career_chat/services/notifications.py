from __future__ import annotations

import logging

import requests

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, token: str | None, user: str | None, timeout: int = 15) -> None:
        self.token = token
        self.user = user
        self.timeout = timeout

    def is_enabled(self) -> bool:
        return bool(self.token and self.user)

    def push(self, message: str) -> bool:
        if not self.is_enabled():
            logger.warning("Pushover is not configured. Message not sent.")
            return False

        try:
            response = requests.post(
                "https://api.pushover.net/1/messages.json",
                data={
                    "token": self.token,
                    "user": self.user,
                    "message": message,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            logger.info("Pushover notification sent successfully.")
            return True
        except requests.RequestException as exc:
            logger.exception("Failed to send Pushover notification: %s", exc)
            return False
