"""Lớp JsonStorage: đọc, ghi, sao lưu và khôi phục file JSON an toàn."""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

import config


class StorageError(Exception):
    """Lỗi đọc/ghi dữ liệu, thông báo đã được viết thân thiện cho người dùng."""


class JsonStorage:
    def __init__(self, path: Path, default_factory: Callable = list,
                 backup_dir: Optional[Path] = None):
        self.path = Path(path)
        self.default_factory = default_factory
        self.backup_dir = Path(backup_dir) if backup_dir else config.BACKUP_DIR

    # ---------- Đọc ----------
    def load(self):
        """Đọc dữ liệu. File chưa có hoặc rỗng -> trả về giá trị mặc định."""
        try:
            with self.path.open("r", encoding="utf-8") as f:
                content = f.read().strip()
        except FileNotFoundError:
            return self.default_factory()
        except PermissionError as e:
            raise StorageError(f"Không có quyền đọc file {self.path.name}") from e
        except UnicodeDecodeError as e:
            raise StorageError(f"File {self.path.name} không phải văn bản UTF-8") from e

        if not content:
            return self.default_factory()
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise StorageError(
                f"File {self.path.name} sai định dạng JSON (dòng {e.lineno}, "
                f"cột {e.colno}). Hãy khôi phục từ bản sao lưu."
            ) from e

    # ---------- Ghi ----------
    def save(self, data) -> None:
        """Ghi an toàn: sao lưu bản cũ, ghi file tạm rồi thay thế."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                self.backup()
            tmp = self.path.with_suffix(self.path.suffix + ".tmp")
            with tmp.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except PermissionError as e:
            raise StorageError(f"Không có quyền ghi file {self.path.name}") from e
        except OSError as e:
            raise StorageError(f"Không ghi được file {self.path.name}: {e}") from e

    # ---------- Sao lưu / khôi phục ----------
    def backup(self) -> Optional[Path]:
        """Sao chép file hiện tại vào thư mục backup, giữ N bản gần nhất."""
        if not self.path.exists():
            return None
        try:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            dest = self.backup_dir / f"{self.path.stem}_{stamp}{self.path.suffix}"
            shutil.copy2(self.path, dest)
            self._prune()
            return dest
        except OSError as e:
            raise StorageError(f"Không sao lưu được {self.path.name}: {e}") from e

    def list_backups(self) -> list:
        if not self.backup_dir.exists():
            return []
        pattern = f"{self.path.stem}_*{self.path.suffix}"
        return sorted(self.backup_dir.glob(pattern))

    def restore_latest(self) -> Path:
        """Khôi phục từ bản sao lưu mới nhất; trả về file đã dùng."""
        backups = self.list_backups()
        if not backups:
            raise StorageError(f"Chưa có bản sao lưu nào của {self.path.name}")
        latest = backups[-1]
        try:
            shutil.copy2(latest, self.path)
        except OSError as e:
            raise StorageError(f"Không khôi phục được {self.path.name}: {e}") from e
        return latest

    def _prune(self) -> None:
        backups = self.list_backups()
        for old in backups[:-config.MAX_BACKUPS_PER_FILE]:
            try:
                old.unlink()
            except OSError:
                pass  # không xóa được bản cũ thì bỏ qua, không ảnh hưởng dữ liệu chính
