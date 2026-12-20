# Ứng dụng quản lý bãi đỗ xe (Đề tài 18)

Học phần Lập trình Python - Bộ môn KHDL & TTNT. Python + Tkinter, lưu dữ liệu bằng JSON.

## Yêu cầu
- Python **3.9 trở lên**
- Tkinter (có sẵn trên Windows/macOS; Linux: `sudo apt install python3-tk`)
- **Không cần cài thư viện ngoài** (xem `requirements.txt`)

## Chạy ứng dụng
```
python main.py                 # chạy bình thường
python main.py --reset-data    # tạo lại dữ liệu mẫu (bản cũ được sao lưu trước)
python main.py --info          # xem thông tin môi trường
python main.py --fetch-weather # lấy dữ liệu thời tiết từ API, lưu data/weather.json
```
Lần chạy đầu tiên, nếu thư mục `data/` trống, ứng dụng tự sinh dữ liệu mẫu (module `random`, có seed)
và tài khoản quản trị mặc định:

| Tài khoản | Mật khẩu | Vai trò |
|---|---|---|
| `admin` | `admin123` | Quản trị viên |

> Hãy đổi mật khẩu ngay sau khi đăng nhập (menu Tài khoản -> Đổi mật khẩu). Người dùng thường tự tạo
> tài khoản ở màn hình đăng nhập (vai trò Người dùng).

## Chạy kiểm thử
```
python -m unittest discover -s tests -v
```
Kết quả: 49/49 test đạt (test API dùng phản hồi giả, không cần Internet). Bảng kiểm thử: `docs/BANG_KIEM_THU.md`.

## Cấu trúc thư mục
```
parking_app/
├── main.py                  # điểm khởi động (sys, argparse, vòng lặp đăng nhập)
├── config.py                # đường dẫn, bảng giá, màu sắc, font, hằng số
├── models/                  # lớp dữ liệu: Vehicle (trừu tượng) + 3 lớp con, ParkingSlot,
│                            #   ParkingTicket, MonthlyPass, Account
├── services/                # JsonStorage, validators (Regex), ParkingManager, PassManager,
│                            #   AccountManager, WeatherService (API), AppContext, seed_data, exporter, activity_log
├── ui/                      # LoginWindow, MainApp, 7 tab, SlotCanvas, BarChart, DatePicker
├── tests/test_parking.py    # 38 test tự động
├── data/                    # file JSON làm việc (tự tạo)
├── data_mau/                # bản dữ liệu mẫu nộp kèm
└── docs/                    # mô tả lớp, phân công, bảng kiểm thử, kịch bản demo
```

## Phân quyền
| Chức năng | Quản trị viên | Người dùng |
|---|---|---|
| Xe vào/ra, xem sơ đồ, tìm kiếm lịch sử, thống kê | Có | Có |
| Thêm/sửa/xóa vé tháng | Có | Chỉ xem |
| Thêm/đổi/xóa ô đỗ, xóa lượt gửi | Có | Không |
| Quản lý tài khoản, khôi phục sao lưu, xem nhật ký | Có | Không |

## Dữ liệu và an toàn
- File: `slots.json`, `tickets.json`, `passes.json`, `accounts.json`; nhật ký thao tác `activity.log`.
- Ghi file an toàn: sao lưu bản cũ vào `data/backup/` (giữ 10 bản/file), ghi file tạm rồi thay thế.
- Mật khẩu được băm PBKDF2-HMAC-SHA256 kèm salt, không lưu mật khẩu thô.
- File hỏng/rỗng/mất: ứng dụng không dừng đột ngột, đề nghị khôi phục từ bản sao lưu.

## Đóng gói và hướng dẫn chi tiết
Xem `HUONG_DAN_CAI_DAT.md` (cài đặt, đóng gói `.exe` bằng `build_exe.bat`, cách sử dụng, lỗi thường gặp).

## Nguồn dữ liệu bên ngoài
Dự báo thời tiết từ API **Open-Meteo** (https://open-meteo.com), giấy phép CC BY 4.0.
