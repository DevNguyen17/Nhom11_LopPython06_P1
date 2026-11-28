"""Kiểm tra dữ liệu nhập: điều kiện + Regular Expression.

Mỗi hàm trả về giá trị đã chuẩn hóa hoặc ném ValueError kèm thông báo
hướng dẫn người dùng cách sửa.
"""
import re
from datetime import date, datetime

import config

# Regex: biển số (đã chuẩn hóa: bỏ khoảng trắng, dấu chấm, gạch ngang)
PLATE_RE = re.compile(r"^\d{2}[A-Z][A-Z0-9]?\d{4,5}$")
# Regex: số điện thoại Việt Nam 10 số
PHONE_RE = re.compile(r"^0\d{9}$")
# Regex: tên đăng nhập
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{4,20}$")
# Regex: ngày dạng YYYY-MM-DD
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Regex: mã ô đỗ, ví dụ A01, B12
SLOT_RE = re.compile(r"^[A-Z]\d{2,3}$")


def normalize_plate(raw: str) -> str:
    """'59-A1 123.45' -> '59A112345'."""
    return re.sub(r"[\s.\-]", "", raw or "").upper()


def validate_plate(raw: str) -> str:
    plate = normalize_plate(raw)
    if not plate:
        raise ValueError("Vui lòng nhập biển số xe")
    if not PLATE_RE.match(plate):
        raise ValueError("Biển số không hợp lệ. Ví dụ đúng: 59A1-123.45 hoặc 51F-123.45")
    return plate


def validate_phone(raw: str) -> str:
    phone = (raw or "").strip()
    if not phone:
        raise ValueError("Vui lòng nhập số điện thoại")
    if not PHONE_RE.match(phone):
        raise ValueError("Số điện thoại gồm 10 chữ số và bắt đầu bằng 0")
    return phone


def validate_username(raw: str) -> str:
    name = (raw or "").strip()
    if not name:
        raise ValueError("Vui lòng nhập tên đăng nhập")
    if not USERNAME_RE.match(name):
        raise ValueError("Tên đăng nhập dài 4–20 ký tự: chữ, số hoặc dấu gạch dưới")
    return name


def validate_password(raw: str) -> str:
    if raw is None or raw == "":
        raise ValueError("Vui lòng nhập mật khẩu")
    if len(raw) < config.MIN_PASSWORD_LEN:
        raise ValueError(f"Mật khẩu phải có ít nhất {config.MIN_PASSWORD_LEN} ký tự")
    return raw


def validate_required(raw: str, label: str) -> str:
    text = " ".join((raw or "").split())
    if not text:
        raise ValueError(f"Vui lòng nhập {label}")
    return text


def validate_vehicle_type(raw: str) -> str:
    if raw not in config.VEHICLE_TYPES:
        raise ValueError("Vui lòng chọn loại xe hợp lệ")
    return raw


def validate_date(raw: str, label: str = "ngày") -> date:
    text = (raw or "").strip()
    if not text:
        raise ValueError(f"Vui lòng nhập {label} (định dạng YYYY-MM-DD)")
    if not DATE_RE.match(text):
        raise ValueError(f"{label.capitalize()} phải có dạng YYYY-MM-DD, ví dụ 2026-03-15")
    try:
        return datetime.strptime(text, config.DATE_FMT).date()
    except ValueError:
        raise ValueError(f"{label.capitalize()} không tồn tại trong lịch: {text}") from None


def validate_slot_id(raw: str) -> str:
    slot_id = (raw or "").strip().upper()
    if not SLOT_RE.match(slot_id):
        raise ValueError("Mã ô đỗ gồm 1 chữ cái và 2–3 chữ số, ví dụ A01")
    return slot_id
