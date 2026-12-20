# Bảng phân công và mức đóng góp


> Tài liệu gồm hai giai đoạn: **giai đoạn 1** (tuần 6–9: nền tảng ứng dụng) và **giai đoạn 2** (tuần 11–14: API, đóng gói, hoàn thiện).

## 1. Giai đoạn 1 (tuần 6–9)

| Thành viên | Vai trò | Phần việc / file phụ trách | Đóng góp |
|---|---|---|---|
| TV1 - **Nhóm trưởng** | Kiến trúc, nghiệp vụ chính, tích hợp | `main.py`, `config.py`, `services/parking_manager.py`, `services/app_context.py`, `ui/main_app.py`, `ui/tab_gate.py`, quản lý tiến độ và Git | 25% |
| TV2 - Dữ liệu và bảo mật | Lưu trữ, tài khoản, dữ liệu mẫu | `services/storage.py`, `services/account_manager.py`, `models/account.py`, `services/seed_data.py`, `services/activity_log.py`, `services/exporter.py`, `ui/login_window.py`, `ui/dialogs.py`, `ui/tab_accounts.py` | 25% |
| TV3 - Giao diện | Tkinter | `ui/styles.py`, `ui/widgets.py`, `ui/slot_canvas.py`, `ui/base_tab.py`, `ui/tab_slots.py`, `ui/tab_history.py`, `ui/tab_passes.py`, `ui/tab_stats.py` | 25% |
| TV4 - Mô hình, kiểm thử, tài liệu | OOP, Regex, test, báo cáo | `models/vehicle.py`, `models/slot.py`, `models/ticket.py`, `models/monthly_pass.py`, `services/validators.py`, `services/pass_manager.py`, `tests/test_parking.py` (38 test), `docs/` | 25% |

- Các ca kiểm thử biên: 0/60/61/1440/1441 phút; vé tháng chồng hạn; 30/02.

## 2. Giai đoạn 2 (tuần 11–14): API, đóng gói, hoàn thiện

| Thành viên | Việc giai đoạn 2 | File phụ trách | Đóng góp |
|---|---|---|---|
| TV1 - **Nhóm trưởng** | **Đóng gói `.exe`** và hướng dẫn cài đặt; xử lý đường dẫn khi chạy từ file đóng gói (`sys.frozen`, `sys.executable`); gắn chức năng thời tiết vào ứng dụng (tab, `AppContext`); tùy chọn dòng lệnh `--fetch-weather` và mã thoát 4 | `build_exe.bat`, `build_exe.sh`, `HUONG_DAN_CAI_DAT.md`, `requirements.txt`, `README.md`, `config.py` (cấu hình API, đường dẫn đóng gói), `main.py`, `services/app_context.py`, `ui/main_app.py` | 25% |
| TV2 - Dữ liệu và bảo mật | **Chức năng Crawl/API**: gọi API Open-Meteo bằng `urllib`, timeout, xử lý lỗi mạng/HTTP/JSON, **làm sạch dữ liệu**, lưu `weather.json`, gợi ý vận hành; chạy lấy **dữ liệu thật** để nộp kèm | `services/weather_service.py`, `data_mau/weather.json` (dữ liệu thật sau khi chạy API) | 25% |
| TV3 - Giao diện | **Tab Thời tiết**: bảng 7 ngày, gợi ý vận hành, ghi nguồn dữ liệu; **gọi API ở luồng nền** (`threading`, `queue`, `after`) để giao diện không bị đứng; chụp ảnh màn hình thật cho báo cáo | `ui/tab_weather.py`, ảnh chụp màn hình | 25% |
| TV4 - Mô hình, kiểm thử, tài liệu | Lớp dữ liệu `WeatherDay`; **11 test API** (TC39–TC49, không cần Internet); cập nhật tài liệu; **báo cáo Word/PDF hoàn chỉnh** (phân tích yêu cầu, bảng mô tả lớp, mục API, đóng gói, kiểm thử); điền kết quả đóng gói vào báo cáo | `models/weather.py`, `tests/test_weather.py`, `docs/` (`BANG_KIEM_THU.md`, `MO_TA_LOP.md`, `KICH_BAN_DEMO.md`, `PHAN_CONG.md`), báo cáo Word/PDF | 25% |

### File mới của giai đoạn 2

| File | Người phụ trách | Nội dung |
|---|---|---|
| `services/weather_service.py` | TV2 | Gọi API, làm sạch, lưu JSON, gợi ý |
| `models/weather.py` | TV4 | `WeatherDay`, bảng mã thời tiết WMO |
| `ui/tab_weather.py` | TV3 | Tab Thời tiết, luồng nền |
| `tests/test_weather.py` | TV4 | 11 test API (tổng 49 test) |
| `build_exe.bat`, `build_exe.sh` | TV1 | Đóng gói bằng PyInstaller |
| `HUONG_DAN_CAI_DAT.md` | TV1 | Cài đặt, đóng gói, sử dụng |
| `data_mau/weather.json` | TV2 | Dữ liệu thật lấy từ API (tạo khi chạy) |

## 3. Ai chịu trách nhiệm cho từng mục chấm điểm

| Mục chấm (thang điểm phần ứng dụng) | Điểm | Người chịu trách nhiệm chính | Hỗ trợ |
|---|---|---|---|
| Giao diện Tkinter | 2,0 | TV3 | TV1 (cửa sổ chính, tab xe vào/ra), TV2 (đăng nhập) |
| CRUD và tìm kiếm | 3,0 | TV1 (xe vào/ra, tìm kiếm, ô đỗ) | TV4 (vé tháng), TV3 (giao diện) |
| Đọc và ghi file JSON | 2,0 | TV2 | TV1 (`_commit`) |
| Crawl dữ liệu hoặc sử dụng API | 1,0 | **TV2** | TV3 (tab), TV4 (test) |
| Tạo tài khoản và phân quyền | 1,0 | TV2 | TV3 (nút khóa theo vai trò), TV1 (tab theo vai trò) |
| Đóng gói ứng dụng | 1,0 | **TV1** | TV3/TV4 (kiểm tra trên máy khác) |
| Thiết kế OOP, Regex, kiểm thử, báo cáo (tiêu chí đánh giá đề tài) | – | TV4 | Cả nhóm |



## 4. Câu hỏi giảng viên có thể hỏi (mỗi người cần trả lời được)

**TV1**
- Vì sao cần `AppContext`? Luồng `check_in` → `check_out` chạy thế nào, ô đỗ và vé đồng bộ ra sao?
- Điều gì xảy ra nếu ghi `tickets.json` thành công nhưng `slots.json` lỗi? (xem `_commit`: nạp lại từ file)
- `sys` được dùng ở đâu? (`main.py`: phiên bản Python, `sys.exit`, mã thoát; `config.py`: `sys.frozen`)
- **Đóng gói:** vì sao khi chạy từ `.exe` phải lấy đường dẫn từ `sys.executable`? `--onefile` và `--windowed` nghĩa là gì?

**TV2**
- Ghi file an toàn hoạt động thế nào? (sao lưu → ghi file `.tmp` → `os.replace`)
- File rỗng / sai định dạng / không có quyền xử lý ra sao? (`JsonStorage.load`)
- Vì sao băm mật khẩu có salt? PBKDF2 khác MD5 chỗ nào? Vì sao `login` trả cùng một thông báo cho sai tên và sai mật khẩu?
- **API thời tiết:** xử lý các lỗi nào (mất mạng, timeout, HTTP, JSON sai, dữ liệu null hoặc ngoài miền giá trị)? Dữ liệu được làm sạch ra sao? Vì sao dùng `urllib` mà không dùng `requests`? Nguồn có yêu cầu ghi nguồn không (CC BY 4.0)?

**TV3**
- Quy tắc `pack`/`grid` và cách làm giao diện co giãn (`columnconfigure`/`rowconfigure` weight).
- `SlotCanvas` kế thừa `tk.Canvas` thế nào? Xử lý click bằng `gettags("current")`.
- Cách sắp xếp Treeview theo số / ngày / chuỗi (`sort_tree`, `_sort_key`).
- **Luồng nền:** vì sao gọi API phải dùng `threading`? `queue` và `after()` dùng để làm gì? Vì sao không sửa widget trực tiếp từ luồng nền?

**TV4**
- Giải thích lớp trừu tượng `Vehicle`, đa hình `calc_fee`, vì sao `Bicycle` ghi đè.
- Giải thích từng Regex trong `validators.py` (`PLATE_RE`, `PHONE_RE`, `DATE_RE`...).
- Các ca kiểm thử biên: 0/60/61/1440/1441 phút; vé tháng chồng hạn; 30/02; mưa 5,0 mm và 4,9 mm.
- **Test API:** làm sao kiểm thử khi không có Internet? (hàm `opener` giả trong `WeatherService`)

**Lưu ý trung thực học thuật:** nếu nhóm dùng công cụ AI hay tham khảo mã, hãy ghi nguồn trong báo cáo, và
mọi thành viên phải đọc, chạy, sửa thử để giải thích được mã nguồn.
