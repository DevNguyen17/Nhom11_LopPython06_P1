# Bảng phân công và mức đóng góp (giai đoạn 1: tuần 6-9)

> Điền họ tên, MSSV và chỉnh tỷ lệ đóng góp theo thực tế của nhóm.

| Thành viên | Vai trò | Phần việc / file phụ trách | Đóng góp |
|---|---|---|---|
| Hà Thái Nguyên - **Nhóm trưởng** | Kiến trúc, nghiệp vụ chính, tích hợp | `main.py`, `config.py`, `services/parking_manager.py`, `services/app_context.py`, `ui/main_app.py`, `ui/tab_gate.py`, quản lý tiến độ và Git | 25% |
| Nguyễn Việt Hoàng - Dữ liệu và bảo mật | Lưu trữ, tài khoản, dữ liệu mẫu | `services/storage.py`, `services/account_manager.py`, `models/account.py`, `services/seed_data.py`, `services/activity_log.py`, `services/exporter.py`, `ui/login_window.py`, `ui/dialogs.py`, `ui/tab_accounts.py` | 25% |
| Phan Công Minh - Giao diện | Tkinter | `ui/styles.py`, `ui/widgets.py`, `ui/slot_canvas.py`, `ui/base_tab.py`, `ui/tab_slots.py`, `ui/tab_history.py`, `ui/tab_passes.py`, `ui/tab_stats.py` | 25% |
|Nguyễn Ngọc Anh Thy - Mô hình, kiểm thử, tài liệu | OOP, Regex, test, báo cáo | `models/vehicle.py`, `models/slot.py`, `models/ticket.py`, `models/monthly_pass.py`, `services/validators.py`, `services/pass_manager.py`, `tests/`, `docs/` | 25% |

## Câu hỏi giảng viên có thể hỏi (mỗi người cần trả lời được)

**TV1**
- Vì sao cần `AppContext`? Luồng `check_in` -> `check_out` chạy thế nào, ô đỗ và vé đồng bộ ra sao?
- Điều gì xảy ra nếu ghi `tickets.json` thành công nhưng `slots.json` lỗi? (xem `_commit`: nạp lại từ file)
- `sys` được dùng ở đâu? (`main.py`: phiên bản Python, `sys.exit`, mã thoát)

**TV2**
- Ghi file an toàn hoạt động thế nào? (sao lưu -> ghi file `.tmp` -> `os.replace`)
- File rỗng / sai định dạng / không có quyền xử lý ra sao? (`JsonStorage.load`)
- Vì sao băm mật khẩu có salt? PBKDF2 khác MD5 chỗ nào? Vì sao `login` trả cùng một thông báo cho sai tên và sai mật khẩu?

**TV3**
- Quy tắc `pack`/`grid` và cách làm giao diện co giãn (`columnconfigure`/`rowconfigure` weight).
- `SlotCanvas` kế thừa `tk.Canvas` thế nào? Xử lý click bằng `gettags("current")`.
- Cách sắp xếp Treeview theo số / ngày / chuỗi (`sort_tree`, `_sort_key`).

**TV4**
- Giải thích lớp trừu tượng `Vehicle`, đa hình `calc_fee`, vì sao `Bicycle` ghi đè.
- Giải thích từng Regex trong `validators.py` (`PLATE_RE`, `PHONE_RE`, `DATE_RE`...).
- Các ca kiểm thử biên: 0/60/61/1440/1441 phút; vé tháng chồng hạn; 30/02.

**Lưu ý trung thực học thuật:** nếu nhóm dùng công cụ AI hay tham khảo mã, hãy ghi nguồn trong báo cáo, và
mọi thành viên phải đọc, chạy, sửa thử để giải thích được mã nguồn.
