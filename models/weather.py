"""Lớp WeatherDay: dự báo thời tiết một ngày (dữ liệu lấy từ API)."""
from datetime import date, datetime
from typing import Optional

import config

# Mã thời tiết WMO mà Open-Meteo trả về -> mô tả tiếng Việt
WMO_DESCRIPTIONS = {
    0: "Trời quang", 1: "Ít mây", 2: "Mây rải rác", 3: "Nhiều mây",
    45: "Sương mù", 48: "Sương mù đóng băng",
    51: "Mưa phùn nhẹ", 53: "Mưa phùn", 55: "Mưa phùn dày",
    56: "Mưa phùn lạnh", 57: "Mưa phùn lạnh dày",
    61: "Mưa nhẹ", 63: "Mưa vừa", 65: "Mưa to",
    66: "Mưa lạnh nhẹ", 67: "Mưa lạnh to",
    71: "Tuyết nhẹ", 73: "Tuyết", 75: "Tuyết dày", 77: "Hạt tuyết",
    80: "Mưa rào nhẹ", 81: "Mưa rào", 82: "Mưa rào rất to",
    85: "Tuyết rào nhẹ", 86: "Tuyết rào to",
    95: "Dông", 96: "Dông kèm mưa đá nhẹ", 99: "Dông kèm mưa đá to",
}


def describe_code(code: Optional[int]) -> str:
    return WMO_DESCRIPTIONS.get(code, "Không rõ") if code is not None else "Không rõ"


class WeatherDay:
    def __init__(self, day: date, temp_max: float, temp_min: Optional[float],
                 rain_mm: float, code: Optional[int] = None):
        self.day = day
        self.temp_max = temp_max
        self.temp_min = temp_min
        self.rain_mm = rain_mm
        self.code = code

    @property
    def description(self) -> str:
        return describe_code(self.code)

    @property
    def is_rainy(self) -> bool:
        return self.rain_mm >= config.RAIN_WARN_MM

    @property
    def is_hot(self) -> bool:
        return self.temp_max >= config.HOT_WARN_C

    def to_dict(self) -> dict:
        return {"date": self.day.strftime(config.DATE_FMT), "temp_max": self.temp_max,
                "temp_min": self.temp_min, "rain_mm": self.rain_mm, "weather_code": self.code}

    @classmethod
    def from_dict(cls, data: dict) -> "WeatherDay":
        return cls(datetime.strptime(data["date"], config.DATE_FMT).date(),
                   float(data["temp_max"]),
                   None if data.get("temp_min") is None else float(data["temp_min"]),
                   float(data["rain_mm"]), data.get("weather_code"))
