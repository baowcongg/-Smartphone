"""Appends one row per sign-up / login event to a CSV that opens directly in Excel.

Best effort: if the file cannot be written (for example Excel has it open and Windows locks it), the event is
still in the database and the login itself is never affected.
"""
import csv
import logging
import threading
from datetime import datetime
from pathlib import Path

from app.core.config import login_csv_path

logger = logging.getLogger(__name__)

HEADER = ["Thời gian", "Sự kiện", "Email", "IP", "Thiết bị"]
KIND_LABEL = {
    "register": "Đăng ký",
    "login": "Đăng nhập",
    "login_failed": "Đăng nhập sai",
    "logout": "Đăng xuất",
}
_lock = threading.Lock()


def _safe_cell(value: str) -> str:
    """Email and user agent come from the client. A cell starting with = + - @ would run as a formula in Excel."""
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def append_event(kind: str, email: str, ip: str, user_agent: str, path: Path | None = None) -> None:
    target = path or login_csv_path()
    if target is None:
        return
    row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # server local time, as Excel shows it
        KIND_LABEL.get(kind, kind),
        _safe_cell(email),
        _safe_cell(ip),
        _safe_cell(user_agent),
    ]
    try:
        with _lock:
            target.parent.mkdir(parents=True, exist_ok=True)
            is_new = not target.exists() or target.stat().st_size == 0
            # utf-8-sig writes a BOM only at the start of a new file, which is what makes Excel read Vietnamese.
            with target.open("a", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle)
                if is_new:
                    writer.writerow(HEADER)
                writer.writerow(row)
    except OSError:
        logger.warning("Could not append to login CSV %s", target, exc_info=True)
