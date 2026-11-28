"""Các loại phương tiện và cách tính phí (lớp trừu tượng + đa hình)."""
import math
from abc import ABC, abstractmethod

import config


class Vehicle(ABC):
    """Lớp trừu tượng: mọi loại xe phải tự định nghĩa cách tính phí."""

    TYPE = ""

    def __init__(self, plate: str):
        self._plate = plate

    @property
    def plate(self) -> str:
        return self._plate

    @property
    def label(self) -> str:
        return config.VEHICLE_LABELS.get(self.TYPE, self.TYPE)

    @abstractmethod
    def calc_fee(self, minutes: int) -> int:
        """Tính phí gửi xe (VNĐ) theo số phút đã gửi."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._plate!r})"


class _HourlyVehicle(Vehicle):
    """Xe tính theo giờ, có trần phí mỗi ngày."""

    def calc_fee(self, minutes: int) -> int:
        if minutes < 0:
            raise ValueError("Số phút gửi xe không được âm")
        rule = config.FEE_RULES[self.TYPE]
        hours = max(1, math.ceil(minutes / 60))   # tối thiểu 1 giờ
        days = max(1, math.ceil(minutes / 1440))
        return min(hours * rule["per_hour"], days * rule["daily_cap"])


class Motorbike(_HourlyVehicle):
    TYPE = "motorbike"


class Car(_HourlyVehicle):
    TYPE = "car"


class Bicycle(Vehicle):
    """Xe đạp: ghi đè phương thức, tính giá đồng hạng mỗi lượt."""

    TYPE = "bicycle"

    def calc_fee(self, minutes: int) -> int:
        if minutes < 0:
            raise ValueError("Số phút gửi xe không được âm")
        return config.FEE_RULES["bicycle"]["flat"]


VEHICLE_CLASSES = {cls.TYPE: cls for cls in (Motorbike, Car, Bicycle)}


def create_vehicle(vehicle_type: str, plate: str) -> Vehicle:
    """Factory: tạo đúng lớp xe theo tên loại."""
    try:
        return VEHICLE_CLASSES[vehicle_type](plate)
    except KeyError:
        raise ValueError(f"Loại xe không được hỗ trợ: {vehicle_type!r}") from None
