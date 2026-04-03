from __future__ import annotations

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


def main() -> None:
    from career_chat.ui import create_app

    app = create_app()
    app.launch()


if __name__ == "__main__":
    main()
