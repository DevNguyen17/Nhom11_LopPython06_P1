"""Ghi nhật ký thao tác quan trọng ra file văn bản."""
import sys
from datetime import datetime

import config


def log_action(user: str, action: str, detail: str = "") -> None:
    """Ghi một dòng nhật ký. Lỗi ghi log không được làm dừng ứng dụng."""
    line = f"{datetime.now().strftime(config.DATETIME_FMT)} | {user} | {action} | {detail}\n"
    try:
        config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with config.LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line)
    except OSError as e:
        print(f"[cảnh báo] không ghi được nhật ký: {e}", file=sys.stderr)


def read_log(max_lines: int = 200) -> list:
    try:
        with config.LOG_FILE.open("r", encoding="utf-8") as f:
            return f.readlines()[-max_lines:]
    except FileNotFoundError:
        return []
    except OSError:
        return []
