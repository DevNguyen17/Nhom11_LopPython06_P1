"""Lớp MonthlyPass: vé tháng."""
from datetime import date, datetime, timedelta
from typing import Optional

import config


def _d(text: str) -> date:
    return datetime.strptime(text, config.DATE_FMT).date()


class MonthlyPass:
    def __init__(self, pass_id: str, plate: str, owner: str, phone: str,
                 vehicle_type: str, start_date: date, end_date: date):
        if end_date < start_date:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu")
        self.pass_id = pass_id
        self.plate = plate
        self.owner = owner
        self.phone = phone
        self.vehicle_type = vehicle_type
        self.start_date = start_date
        self.end_date = end_date

    def is_active(self, on: Optional[date] = None) -> bool:
        on = on or date.today()
        return self.start_date <= on <= self.end_date

    def days_left(self, on: Optional[date] = None) -> int:
        return (self.end_date - (on or date.today())).days

    def extend(self, days: int = config.MONTHLY_DAYS) -> None:
        """Gia hạn: tính từ ngày hết hạn (nếu còn hạn) hoặc từ hôm nay."""
        base = max(self.end_date, date.today())
        self.end_date = base + timedelta(days=days)

    def to_dict(self) -> dict:
        return {
            "pass_id": self.pass_id, "plate": self.plate, "owner": self.owner,
            "phone": self.phone, "vehicle_type": self.vehicle_type,
            "start_date": self.start_date.strftime(config.DATE_FMT),
            "end_date": self.end_date.strftime(config.DATE_FMT),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MonthlyPass":
        return cls(data["pass_id"], data["plate"], data["owner"], data["phone"],
                   data["vehicle_type"], _d(data["start_date"]), _d(data["end_date"]))
