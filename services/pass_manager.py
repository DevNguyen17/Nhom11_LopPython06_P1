"""PassManager: quản lý vé tháng (CRUD, tìm kiếm, cảnh báo hết hạn)."""
from datetime import date, timedelta
from typing import Optional

import config
from models.monthly_pass import MonthlyPass
from services import validators as v
from services.storage import JsonStorage


class PassManager:
    def __init__(self, storage: JsonStorage):
        self.storage = storage
        self.passes = []
        self.reload()

    def reload(self) -> None:
        self.passes = [MonthlyPass.from_dict(d) for d in self.storage.load()]

    def _save(self) -> None:
        self.storage.save([p.to_dict() for p in self.passes])

    def _next_id(self) -> str:
        nums = [int(p.pass_id[1:]) for p in self.passes
                if p.pass_id[1:].isdigit()]
        return f"P{(max(nums) + 1) if nums else 1:03d}"

    def get(self, pass_id: str) -> Optional[MonthlyPass]:
        return next((p for p in self.passes if p.pass_id == pass_id), None)

    # ---------- Create ----------
    def add(self, plate: str, owner: str, phone: str, vehicle_type: str,
            start_date: str, end_date: str = "") -> MonthlyPass:
        plate = v.validate_plate(plate)
        owner = v.validate_required(owner, "họ tên chủ xe")
        phone = v.validate_phone(phone)
        vehicle_type = v.validate_vehicle_type(vehicle_type)
        start = v.validate_date(start_date, "ngày bắt đầu")
        end = (v.validate_date(end_date, "ngày kết thúc") if end_date.strip()
               else start + timedelta(days=config.MONTHLY_DAYS - 1))
        if end < start:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu")
        for p in self.passes:                       # ràng buộc: không chồng hạn
            if p.plate == plate and p.end_date >= start and p.start_date <= end:
                raise ValueError(f"Biển số {plate} đã có vé tháng còn hiệu lực "
                                 f"trong khoảng thời gian này ({p.pass_id})")
        new_pass = MonthlyPass(self._next_id(), plate, owner, phone,
                               vehicle_type, start, end)
        self.passes.append(new_pass)
        self._save()
        return new_pass

    # ---------- Update ----------
    def update(self, pass_id: str, owner: str, phone: str, vehicle_type: str,
               start_date: str, end_date: str) -> MonthlyPass:
        target = self.get(pass_id)
        if target is None:
            raise ValueError("Không tìm thấy vé tháng cần cập nhật")
        owner = v.validate_required(owner, "họ tên chủ xe")
        phone = v.validate_phone(phone)
        vehicle_type = v.validate_vehicle_type(vehicle_type)
        start = v.validate_date(start_date, "ngày bắt đầu")
        end = v.validate_date(end_date, "ngày kết thúc")
        if end < start:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu")
        for p in self.passes:
            if (p is not target and p.plate == target.plate
                    and p.end_date >= start and p.start_date <= end):
                raise ValueError(f"Khoảng thời gian bị chồng với vé {p.pass_id}")
        target.owner, target.phone, target.vehicle_type = owner, phone, vehicle_type
        target.start_date, target.end_date = start, end
        self._save()
        return target

    def extend(self, pass_id: str) -> MonthlyPass:
        target = self.get(pass_id)
        if target is None:
            raise ValueError("Không tìm thấy vé tháng cần gia hạn")
        target.extend()
        self._save()
        return target

    # ---------- Delete ----------
    def delete(self, pass_id: str) -> None:
        target = self.get(pass_id)
        if target is None:
            raise ValueError("Không tìm thấy vé tháng cần xóa")
        self.passes.remove(target)
        self._save()

    # ---------- Search ----------
    def search(self, keyword: str = "", only_expiring: bool = False,
               vehicle_type: str = "") -> list:
        kw = (keyword or "").strip().lower()
        kw_plate = v.normalize_plate(keyword or "").lower()
        result = []
        for p in self.passes:
            if kw and not (kw in p.owner.lower() or kw in p.phone
                           or (kw_plate and kw_plate in p.plate.lower())
                           or kw in p.pass_id.lower()):
                continue
            if vehicle_type and p.vehicle_type != vehicle_type:
                continue
            if only_expiring and not self.is_expiring(p):
                continue
            result.append(p)
        return result

    @staticmethod
    def is_expiring(p: MonthlyPass, on: Optional[date] = None) -> bool:
        return p.is_active(on) and p.days_left(on) <= config.PASS_WARNING_DAYS

    def expiring(self, on: Optional[date] = None) -> list:
        return [p for p in self.passes if self.is_expiring(p, on)]

    def find_active(self, plate: str, on: Optional[date] = None) -> Optional[MonthlyPass]:
        return next((p for p in self.passes
                     if p.plate == plate and p.is_active(on)), None)
