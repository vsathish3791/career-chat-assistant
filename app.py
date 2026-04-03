"""Hugging Face Spaces entrypoint — exposes `demo` for Gradio."""

from __future__ import annotations

from career_chat.ui import create_app

demo = create_app()
