"""WeatherService: lấy dự báo thời tiết từ API Open-Meteo, làm sạch và lưu JSON.

- Dùng thư viện chuẩn `urllib` (không cần cài thêm gói).
- Xử lý: mất kết nối, hết thời gian chờ, lỗi HTTP, JSON sai, dữ liệu thiếu/không hợp lệ.
- Kết quả lưu vào data/weather.json để dùng offline.
"""
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Callable, Optional

import config
from models.weather import WeatherDay
from services.storage import JsonStorage, StorageError
from services.validators import validate_date

DAILY_FIELDS = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum", "weather_code")


class WeatherError(Exception):
    """Lỗi khi lấy hoặc xử lý dữ liệu thời tiết (thông báo đã thân thiện)."""


class WeatherService:
    def __init__(self, storage: JsonStorage, opener: Optional[Callable] = None):
        self.storage = storage
        self._opener = opener or urllib.request.urlopen   # có thể thay bằng hàm giả khi kiểm thử

    # ---------- Gọi API ----------
    def build_url(self, days: int = config.WEATHER_DAYS) -> str:
        params = {
            "latitude": config.WEATHER_LAT, "longitude": config.WEATHER_LON,
            "daily": ",".join(DAILY_FIELDS), "timezone": config.WEATHER_TIMEZONE,
            "forecast_days": days,
        }
        return config.WEATHER_API_URL + "?" + urllib.parse.urlencode(params, safe=",")

    def download(self, days: int = config.WEATHER_DAYS) -> dict:
        request = urllib.request.Request(
            self.build_url(days), headers={"User-Agent": "ParkingApp-StudentProject/1.0"})
        try:
            with self._opener(request, timeout=config.WEATHER_TIMEOUT) as response:
                raw = response.read()
        except urllib.error.HTTPError as e:
            raise WeatherError(f"Máy chủ thời tiết báo lỗi (mã {e.code}). Hãy thử lại sau.") from e
        except urllib.error.URLError as e:
            if isinstance(e.reason, TimeoutError):
                raise WeatherError("Hết thời gian chờ máy chủ thời tiết. Kiểm tra mạng rồi thử lại.") from e
            raise WeatherError("Không kết nối được máy chủ thời tiết. Kiểm tra kết nối Internet.") from e
        except TimeoutError as e:
            raise WeatherError("Hết thời gian chờ máy chủ thời tiết. Kiểm tra mạng rồi thử lại.") from e
        except OSError as e:
            raise WeatherError(f"Lỗi mạng khi lấy dữ liệu thời tiết: {e}") from e
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            raise WeatherError("Dữ liệu thời tiết trả về không phải JSON hợp lệ.") from e

    # ---------- Làm sạch dữ liệu ----------
    @staticmethod
    def parse(payload) -> tuple:
        """Trả về (danh sách WeatherDay hợp lệ, số ngày bị loại)."""
        if not isinstance(payload, dict) or not isinstance(payload.get("daily"), dict):
            raise WeatherError("Dữ liệu thời tiết thiếu phần 'daily'.")
        daily = payload["daily"]
        missing = [k for k in ("time",) + DAILY_FIELDS if not isinstance(daily.get(k), list)]
        if missing:
            raise WeatherError("Dữ liệu thời tiết thiếu trường: " + ", ".join(missing))
        days, skipped = [], 0
        for i, raw_date in enumerate(daily["time"]):
            try:
                day = validate_date(str(raw_date))
                t_max = float(daily["temperature_2m_max"][i])
                rain = float(daily["precipitation_sum"][i])
                t_min_raw = daily["temperature_2m_min"][i]
                t_min = None if t_min_raw is None else float(t_min_raw)
                code_raw = daily["weather_code"][i]
                code = None if code_raw is None else int(code_raw)
            except (ValueError, TypeError, IndexError):     # thiếu (null), sai kiểu hoặc sai ngày
                skipped += 1
                continue
            if (not -90 <= t_max <= 60 or not 0 <= rain <= 1000
                    or (t_min is not None and not -90 <= t_min <= 60)):
                skipped += 1                                  # ngoài miền giá trị hợp lý
                continue
            days.append(WeatherDay(day, t_max, t_min, rain, code))
        if not days:
            raise WeatherError("Không có ngày nào có dữ liệu hợp lệ.")
        return days, skipped

    # ---------- Lưu / đọc JSON ----------
    def save(self, days: list, fetched_at: Optional[datetime] = None) -> str:
        fetched = (fetched_at or datetime.now()).strftime(config.DATETIME_FMT)
        self.storage.save({
            "source": config.WEATHER_SOURCE, "license": config.WEATHER_LICENSE,
            "location": {"name": config.WEATHER_PLACE, "latitude": config.WEATHER_LAT,
                         "longitude": config.WEATHER_LON},
            "fetched_at": fetched, "days": [d.to_dict() for d in days]})
        return fetched

    def load_cached(self) -> tuple:
        """Trả về (danh sách ngày, thời điểm cập nhật) từ file; chưa có file -> ([], None)."""
        data = self.storage.load()
        if not data:
            return [], None
        try:
            return [WeatherDay.from_dict(d) for d in data["days"]], data.get("fetched_at")
        except (KeyError, ValueError, TypeError) as e:
            raise StorageError("File weather.json có cấu trúc không đúng. Hãy cập nhật lại từ API.") from e

    def fetch_and_save(self, days: int = config.WEATHER_DAYS) -> tuple:
        """Gọi API -> làm sạch -> lưu JSON. Trả về (ngày, thời điểm, số ngày bị loại)."""
        parsed, skipped = self.parse(self.download(days))
        return parsed, self.save(parsed), skipped

    # ---------- Gợi ý vận hành ----------
    @staticmethod
    def advice(days: list) -> list:
        tips = []
        for d in days:
            label = d.day.strftime("%d/%m")
            if d.is_rainy:
                tips.append(f"{label}: dự báo mưa {d.rain_mm:.1f} mm - nhắc khách xe máy, ưu tiên khu có mái che, kiểm tra thoát nước.")
            if d.is_hot:
                tips.append(f"{label}: nắng nóng {d.temp_max:.0f}°C - ưu tiên ô có bóng râm cho xe ô tô.")
        return tips or ["Thời tiết thuận lợi, không có cảnh báo trong giai đoạn dự báo."]
