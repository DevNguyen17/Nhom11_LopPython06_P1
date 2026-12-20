"""Kiểm thử chức năng lấy dữ liệu từ API thời tiết (không cần Internet).

Dùng hàm `opener` giả để mô phỏng phản hồi của máy chủ, lỗi mạng, hết thời gian chờ...
Chạy:  python -m unittest discover -s tests -v
"""
import json
import sys
import tempfile
import unittest
import urllib.error
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from models.weather import WeatherDay, describe_code  # noqa: E402
from services.storage import JsonStorage, StorageError  # noqa: E402
from services.weather_service import WeatherError, WeatherService  # noqa: E402


def payload(times=None, tmax=None, tmin=None, rain=None, code=None):
    times = times or ["2026-12-01", "2026-12-02", "2026-12-03"]
    n = len(times)
    return {"daily": {
        "time": times,
        "temperature_2m_max": tmax if tmax is not None else [33.1, 34.0, 31.5][:n],
        "temperature_2m_min": tmin if tmin is not None else [25.0, 25.5, 24.8][:n],
        "precipitation_sum": rain if rain is not None else [0.0, 12.4, 2.0][:n],
        "weather_code": code if code is not None else [1, 63, 3][:n]}}


class FakeResponse:
    def __init__(self, body: bytes): self.body = body
    def read(self): return self.body
    def __enter__(self): return self
    def __exit__(self, *a): return False


def opener_returning(data, calls=None):
    def opener(request, timeout=None):
        if calls is not None: calls.append((request.full_url, timeout))
        body = data if isinstance(data, bytes) else json.dumps(data).encode("utf-8")
        return FakeResponse(body)
    return opener


def opener_raising(exc):
    def opener(request, timeout=None): raise exc
    return opener


class TestWeather(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.storage = JsonStorage(self.dir / "weather.json", default_factory=dict,
                                   backup_dir=self.dir / "bk")

    def tearDown(self):
        self._tmp.cleanup()

    def service(self, opener):
        return WeatherService(self.storage, opener)

    def test_tc39_parse_valid(self):
        """TC39 - Phản hồi API hợp lệ -> danh sách ngày đúng giá trị."""
        days, skipped = WeatherService.parse(payload())
        self.assertEqual((len(days), skipped), (3, 0))
        self.assertEqual(days[1].day, date(2026, 12, 2))
        self.assertEqual((days[1].temp_max, days[1].rain_mm), (34.0, 12.4))
        self.assertEqual(days[1].description, "Mưa vừa")

    def test_tc40_cleaning_removes_bad_rows(self):
        """TC40 - Làm sạch: bỏ ngày null, sai ngày, ngoài miền giá trị."""
        bad = payload(times=["2026-12-01", "2026-02-30", "2026-12-03", "2026-12-04", "2026-12-05"],
                      tmax=[30.0, 30.0, None, 99.0, 31.0], tmin=[25.0] * 5,
                      rain=[1.0, 1.0, 1.0, 1.0, -3.0], code=[1] * 5)
        days, skipped = WeatherService.parse(bad)
        self.assertEqual([d.day for d in days], [date(2026, 12, 1)])
        self.assertEqual(skipped, 4)

    def test_tc41_missing_fields(self):
        """TC41 - Thiếu trường dữ liệu -> WeatherError nêu tên trường."""
        data = payload(); del data["daily"]["precipitation_sum"]
        with self.assertRaises(WeatherError) as cm:
            WeatherService.parse(data)
        self.assertIn("precipitation_sum", str(cm.exception))
        with self.assertRaises(WeatherError):
            WeatherService.parse({"unexpected": 1})
        with self.assertRaises(WeatherError):
            WeatherService.parse(payload(times=["2026-12-01"], tmax=[None], tmin=[None], rain=[None], code=[None]))

    def test_tc42_http_error(self):
        """TC42 - Máy chủ trả mã lỗi 500 -> WeatherError nêu mã lỗi."""
        err = urllib.error.HTTPError("u", 500, "Server Error", {}, None)
        with self.assertRaises(WeatherError) as cm:
            self.service(opener_raising(err)).download()
        self.assertIn("500", str(cm.exception))

    def test_tc43_no_connection(self):
        """TC43 - Mất mạng -> thông báo kết nối, không crash."""
        err = urllib.error.URLError(OSError("Network is unreachable"))
        with self.assertRaises(WeatherError) as cm:
            self.service(opener_raising(err)).download()
        self.assertIn("kết nối", str(cm.exception))

    def test_tc44_timeout(self):
        """TC44 - Hết thời gian chờ (cả dạng URLError và TimeoutError)."""
        for exc in (urllib.error.URLError(TimeoutError("timed out")), TimeoutError("timed out")):
            with self.assertRaises(WeatherError) as cm:
                self.service(opener_raising(exc)).download()
            self.assertIn("thời gian chờ", str(cm.exception))

    def test_tc45_invalid_json(self):
        """TC45 - Máy chủ trả dữ liệu không phải JSON."""
        with self.assertRaises(WeatherError):
            self.service(opener_returning(b"<html>Bad gateway</html>")).download()
        with self.assertRaises(WeatherError):
            self.service(opener_returning(b"\xff\xfe\x00")).download()

    def test_tc46_fetch_and_save_json(self):
        """TC46 - Gọi API -> làm sạch -> ghi weather.json kèm nguồn, đọc lại đúng."""
        calls = []
        svc = self.service(opener_returning(payload(), calls))
        days, fetched_at, skipped = svc.fetch_and_save()
        saved = json.loads((self.dir / "weather.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["source"], config.WEATHER_SOURCE)
        self.assertEqual(saved["fetched_at"], fetched_at)
        self.assertEqual(len(saved["days"]), 3)
        cached, when = svc.load_cached()
        self.assertEqual([d.to_dict() for d in cached], [d.to_dict() for d in days])
        self.assertEqual(when, fetched_at)
        url, timeout = calls[0]                       # tham số gọi API đúng
        self.assertIn("latitude=10.8231", url)
        self.assertIn("timezone=Asia%2FBangkok", url)
        self.assertEqual(timeout, config.WEATHER_TIMEOUT)

    def test_tc47_cache_missing_or_corrupt(self):
        """TC47 - Chưa có file cache -> rỗng; file sai cấu trúc/sai JSON -> StorageError."""
        svc = self.service(opener_returning(payload()))
        self.assertEqual(svc.load_cached(), ([], None))
        self.storage.save({"days": [{"date": "bad"}]})
        with self.assertRaises(StorageError):
            svc.load_cached()
        (self.dir / "weather.json").write_text("{hong", encoding="utf-8")
        with self.assertRaises(StorageError):
            svc.load_cached()

    def test_tc48_advice(self):
        """TC48 - Gợi ý vận hành: ngày mưa, nắng nóng, thời tiết tốt (giá trị biên 5 mm / 36°C)."""
        rainy = WeatherDay(date(2026, 12, 2), 30.0, 25.0, 5.0, 63)
        hot = WeatherDay(date(2026, 12, 3), 36.0, 27.0, 0.0, 0)
        fine = WeatherDay(date(2026, 12, 4), 33.0, 26.0, 4.9, 1)
        self.assertIn("mưa", WeatherService.advice([rainy])[0])
        self.assertIn("nắng nóng", WeatherService.advice([hot])[0])
        self.assertIn("thuận lợi", WeatherService.advice([fine])[0])

    def test_tc49_weather_codes(self):
        """TC49 - Mô tả mã thời tiết: mã đã biết, mã lạ, không có mã."""
        self.assertEqual(describe_code(0), "Trời quang")
        self.assertEqual(describe_code(95), "Dông")
        self.assertEqual(describe_code(12345), "Không rõ")
        self.assertEqual(describe_code(None), "Không rõ")


if __name__ == "__main__":
    unittest.main(verbosity=2)
