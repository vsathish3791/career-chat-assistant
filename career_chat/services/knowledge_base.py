from __future__ import annotations

import logging
from pathlib import Path

from pypdf import PdfReader

logger = logging.getLogger(__name__)


class KnowledgeBase:
    def __init__(self, summary_path: Path, linkedin_pdf_path: Path) -> None:
        self.summary = self._load_summary(summary_path)
        self.linkedin = self._load_linkedin(linkedin_pdf_path)

    @staticmethod
    def _load_summary(path: Path) -> str:
        if not path.exists():
            logger.warning("Summary file not found: %s", path)
            return ""

        try:
            text = path.read_text(encoding="utf-8-sig").strip()
            if text:
                logger.info("Loaded summary from %s (%s characters)", path, len(text))
            else:
                logger.warning("Summary file is empty: %s", path)
            return text
        except Exception as exc:
            logger.exception("Failed to read summary file: %s", exc)
            return ""

    @staticmethod
    def _load_linkedin(path: Path) -> str:
        if not path.exists():
            logger.warning("LinkedIn PDF not found: %s", path)
            return ""

        extracted_pages: list[str] = []

        try:
            reader = PdfReader(str(path))
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_pages.append(text.strip())
            merged = "\n\n".join(extracted_pages)
            if merged:
                logger.info(
                    "Loaded LinkedIn PDF from %s (%s characters, %s pages with text)",
                    path,
                    len(merged),
                    len(extracted_pages),
                )
            else:
                logger.warning(
                    "LinkedIn PDF has no extractable text (often scanned/image PDFs): %s",
                    path,
                )
            return merged
        except Exception as exc:
            logger.exception("Failed to read LinkedIn PDF: %s", exc)
            return ""
