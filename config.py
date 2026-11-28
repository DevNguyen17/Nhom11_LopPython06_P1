"""Cấu hình và hằng số toàn ứng dụng.

Mọi đường dẫn, bảng giá, tham số mặc định và thiết lập giao diện
đều đặt ở đây để không phải sửa trong code xử lý.
"""
from pathlib import Path

APP_NAME = "Quản lý bãi đỗ xe"
APP_VERSION = "0.9 (giai đoạn 1)"

# ---------- Đường dẫn (tương đối theo vị trí project) ----------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
BACKUP_DIR = DATA_DIR / "backup"
EXPORT_DIR = BASE_DIR / "exports"

SLOTS_FILE = DATA_DIR / "slots.json"
TICKETS_FILE = DATA_DIR / "tickets.json"
PASSES_FILE = DATA_DIR / "passes.json"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
LOG_FILE = DATA_DIR / "activity.log"

MAX_BACKUPS_PER_FILE = 10  # số bản sao lưu giữ lại cho mỗi file

# ---------- Định dạng thời gian ----------
DATETIME_FMT = "%Y-%m-%d %H:%M:%S"
DATE_FMT = "%Y-%m-%d"

# ---------- Loại xe ----------
VEHICLE_TYPES = ("motorbike", "car", "bicycle")
VEHICLE_LABELS = {
    "motorbike": "Xe máy",
    "car": "Ô tô",
    "bicycle": "Xe đạp",
}

# ---------- Bảng giá gửi xe (VNĐ) ----------
FEE_RULES = {
    "motorbike": {"per_hour": 3000, "daily_cap": 20000},
    "car": {"per_hour": 10000, "daily_cap": 80000},
    "bicycle": {"flat": 2000},
}
# Giá vé tháng (VNĐ / 30 ngày)
MONTHLY_PRICE = {"motorbike": 120000, "car": 800000, "bicycle": 50000}
MONTHLY_DAYS = 30
PASS_WARNING_DAYS = 7  # cảnh báo vé tháng sắp hết hạn

# ---------- Tài khoản ----------
ROLE_ADMIN = "admin"
ROLE_USER = "user"
ROLE_LABELS = {ROLE_ADMIN: "Quản trị viên", ROLE_USER: "Người dùng"}
MIN_PASSWORD_LEN = 6
PBKDF2_ITERATIONS = 100_000
# Tài khoản quản trị tạo lần đầu. Hãy đổi mật khẩu sau khi đăng nhập.
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"

# ---------- Dữ liệu mẫu ----------
SEED_RANDOM = 2024
SEED_ZONES = (("A", "motorbike", 20), ("B", "car", 12), ("C", "bicycle", 10))

# ---------- Giao diện ----------
FONT_MAIN = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 16, "bold")
COLOR_BG = "#F4F6F8"
COLOR_PRIMARY = "#1565C0"
COLOR_FREE = "#4CAF50"
COLOR_OCCUPIED = "#E53935"
COLOR_SELECTED = "#FFB300"
COLOR_TEXT_LIGHT = "#FFFFFF"
PAD = 6
