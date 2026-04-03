from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


def package_root() -> Path:
    """Directory of the `career_chat` package (…/career_chat). Profile assets default to …/career_chat/me."""
    return Path(__file__).resolve().parent


def _path_from_env(var: str, fallback: Path) -> Path:
    raw = os.getenv(var)
    if raw:
        return Path(raw).expanduser().resolve()
    return fallback


load_dotenv(override=True)


@dataclass
class AppConfig:
    model_name: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    pushover_token: str | None = field(default_factory=lambda: os.getenv("PUSHOVER_TOKEN"))
    pushover_user: str | None = field(default_factory=lambda: os.getenv("PUSHOVER_USER"))
    me_dir: Path = field(
        default_factory=lambda: _path_from_env("CAREER_CHAT_ME_DIR", package_root() / "me"),
    )
    request_timeout_seconds: int = 15

    @property
    def linkedin_pdf(self) -> Path:
        return _path_from_env("CAREER_CHAT_LINKEDIN_PDF", self.me_dir / "linkedin.pdf")

    @property
    def summary_txt(self) -> Path:
        return _path_from_env("CAREER_CHAT_SUMMARY_PATH", self.me_dir / "summary.txt")
