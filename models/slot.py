"""Lớp ParkingSlot: một ô đỗ xe."""
import config

STATUS_FREE = "free"
STATUS_OCCUPIED = "occupied"


class ParkingSlot:
    def __init__(self, slot_id: str, zone: str, vehicle_type: str,
                 status: str = STATUS_FREE):
        if not slot_id or not str(slot_id).strip():
            raise ValueError("Mã ô đỗ không được để trống")
        if vehicle_type not in config.VEHICLE_TYPES:
            raise ValueError(f"Loại xe không hợp lệ: {vehicle_type!r}")
        self._slot_id = str(slot_id).strip().upper()
        self.zone = str(zone).strip().upper()
        self.vehicle_type = vehicle_type
        self.status = status

    @property
    def slot_id(self) -> str:
        return self._slot_id

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        if value not in (STATUS_FREE, STATUS_OCCUPIED):
            raise ValueError(f"Trạng thái ô đỗ không hợp lệ: {value!r}")
        self._status = value

    @property
    def is_free(self) -> bool:
        return self._status == STATUS_FREE

    def to_dict(self) -> dict:
        return {"slot_id": self._slot_id, "zone": self.zone,
                "vehicle_type": self.vehicle_type, "status": self._status}

    @classmethod
    def from_dict(cls, data: dict) -> "ParkingSlot":
        return cls(data["slot_id"], data["zone"], data["vehicle_type"],
                   data.get("status", STATUS_FREE))
