"""Lớp ParkingTicket: một lượt gửi xe."""
from datetime import datetime
from typing import Optional

import config


def _parse(text: Optional[str]) -> Optional[datetime]:
    return datetime.strptime(text, config.DATETIME_FMT) if text else None


def _fmt(value: Optional[datetime]) -> Optional[str]:
    return value.strftime(config.DATETIME_FMT) if value else None


class ParkingTicket:
    def __init__(self, ticket_id: str, plate: str, vehicle_type: str,
                 slot_id: str, time_in: datetime,
                 time_out: Optional[datetime] = None, fee: int = 0,
                 is_monthly: bool = False):
        self.ticket_id = ticket_id
        self.plate = plate
        self.vehicle_type = vehicle_type
        self.slot_id = slot_id
        self.time_in = time_in
        self.time_out = time_out
        self.fee = fee
        self.is_monthly = is_monthly

    @property
    def is_open(self) -> bool:
        """True nếu xe vẫn đang ở trong bãi."""
        return self.time_out is None

    def minutes_parked(self, now: Optional[datetime] = None) -> int:
        end = self.time_out or now or datetime.now()
        return max(0, int((end - self.time_in).total_seconds() // 60))

    def to_dict(self) -> dict:
        return {
            "ticket_id": self.ticket_id, "plate": self.plate,
            "vehicle_type": self.vehicle_type, "slot_id": self.slot_id,
            "time_in": _fmt(self.time_in), "time_out": _fmt(self.time_out),
            "fee": self.fee, "is_monthly": self.is_monthly,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ParkingTicket":
        return cls(
            data["ticket_id"], data["plate"], data["vehicle_type"],
            data["slot_id"], _parse(data["time_in"]), _parse(data.get("time_out")),
            int(data.get("fee", 0)), bool(data.get("is_monthly", False)),
        )
