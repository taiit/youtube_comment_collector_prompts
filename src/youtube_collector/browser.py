from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any, Callable

from cloakbrowser import launch_persistent_context

LOG = logging.getLogger(__name__)


class BrowserSession:
    def __init__(self, profile_dir: Path, headless: bool, timeout_ms: int) -> None:
        self.profile_dir = profile_dir
        self.headless = headless
        self.timeout_ms = timeout_ms
        self.context: Any = None
        self.page: Any = None

    def __enter__(self) -> "BrowserSession":
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        LOG.info("browser_start profile=%s headless=%s", self.profile_dir, self.headless)
        self.context = launch_persistent_context(
            self.profile_dir,
            headless=self.headless,
            locale="vi-VN",
            timezone="Asia/Ho_Chi_Minh",
            viewport={"width": 1440, "height": 1000},
        )
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        self.page.set_default_timeout(self.timeout_ms)
        self.page.goto("https://www.youtube.com/", wait_until="domcontentloaded")
        LOG.info("browser_health status=ok url=%s", self.page.url)
        return self

    def retry(self, label: str, operation: Callable[[], Any], attempts: int = 3) -> Any:
        last: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                return operation()
            except Exception as exc:
                last = exc
                LOG.warning("browser_retry operation=%s attempt=%s error=%r", label, attempt, exc)
                if attempt < attempts:
                    time.sleep(2 ** (attempt - 1))
        assert last is not None
        raise last

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        LOG.info("browser_close profile=%s", self.profile_dir)
        if self.context is not None:
            self.context.close()
