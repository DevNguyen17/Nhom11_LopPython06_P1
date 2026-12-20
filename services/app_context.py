"""AppContext: gom storage và các manager để giao diện dùng chung."""
from pathlib import Path
from typing import Optional

import config
from services.account_manager import AccountManager
from services.parking_manager import ParkingManager
from services.pass_manager import PassManager
from services.seed_data import build_sample_data
from services.storage import JsonStorage
from services.weather_service import WeatherService


class AppContext:
    def __init__(self, data_dir: Optional[Path] = None,
                 backup_dir: Optional[Path] = None, auto_load: bool = True):
        data_dir = Path(data_dir) if data_dir else config.DATA_DIR
        backup_dir = Path(backup_dir) if backup_dir else data_dir / "backup"
        self.data_dir = data_dir
        self.slot_storage = JsonStorage(data_dir / "slots.json", backup_dir=backup_dir)
        self.ticket_storage = JsonStorage(data_dir / "tickets.json", backup_dir=backup_dir)
        self.pass_storage = JsonStorage(data_dir / "passes.json", backup_dir=backup_dir)
        self.account_storage = JsonStorage(data_dir / "accounts.json", backup_dir=backup_dir)
        self.weather_storage = JsonStorage(data_dir / "weather.json", default_factory=dict,
                                           backup_dir=backup_dir)
        self.weather = WeatherService(self.weather_storage)
        self.accounts = self.passes = self.parking = None
        if auto_load:
            self.load()

    def load(self) -> None:
        """Nạp dữ liệu và dựng các manager. Có thể ném StorageError nếu file hỏng."""
        self.ensure_sample_data()
        self.accounts = AccountManager(self.account_storage)
        self.passes = PassManager(self.pass_storage)
        self.parking = ParkingManager(self.slot_storage, self.ticket_storage, self.passes)

    @property
    def storages(self) -> list:
        return [self.slot_storage, self.ticket_storage, self.pass_storage,
                self.account_storage, self.weather_storage]

    def ensure_sample_data(self, force: bool = False) -> bool:
        """Tạo dữ liệu mẫu nếu chưa có (hoặc force=True). Trả về True nếu đã tạo."""
        if not force and self.slot_storage.load():
            return False
        slots, tickets, passes = build_sample_data()
        self.slot_storage.save([s.to_dict() for s in slots])
        self.ticket_storage.save([t.to_dict() for t in tickets])
        self.pass_storage.save([p.to_dict() for p in passes])
        return True

    def reload_all(self) -> None:
        self.accounts.reload()
        self.passes.reload()
        self.parking.reload()

    def backup_all(self) -> int:
        count = 0
        for st in self.storages:
            if st.backup() is not None:
                count += 1
        return count

    def restore_files(self) -> int:
        """Khôi phục các file dữ liệu từ bản sao lưu mới nhất (chưa nạp lại manager)."""
        count = 0
        for st in self.storages:
            if st.list_backups():
                st.restore_latest()
                count += 1
        return count

    def restore_all(self) -> int:
        count = self.restore_files()
        self.reload_all()
        return count
