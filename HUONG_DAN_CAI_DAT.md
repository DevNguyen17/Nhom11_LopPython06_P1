# Hướng dẫn cài đặt và sử dụng - Ứng dụng quản lý bãi đỗ xe

## 1. Chạy từ mã nguồn
**Yêu cầu:** Python 3.9 trở lên (đã chạy thử trên 3.12 và 3.15.2), Tkinter (có sẵn khi cài Python từ python.org;
Linux: `sudo apt install python3-tk`). Không cần cài thêm thư viện.

```
python --version
python main.py
```
Đăng nhập lần đầu: `admin` / `admin123` (nên đổi mật khẩu ngay: menu Tài khoản -> Đổi mật khẩu).
Lần chạy đầu tiên ứng dụng tự tạo thư mục `data/` cùng dữ liệu mẫu (42 ô đỗ, 58 lượt gửi, 5 vé tháng).

Tùy chọn dòng lệnh:

| Lệnh | Tác dụng |
|---|---|
| `python main.py --reset-data` | Tạo lại dữ liệu mẫu (bản cũ được sao lưu trước) |
| `python main.py --fetch-weather` | Lấy dự báo thời tiết từ API, lưu `data/weather.json` (không mở giao diện) |
| `python main.py --info` | In phiên bản Python và thư mục dữ liệu |

## 2. Đóng gói thành file .exe (Windows)
1. Cài Python (tích "Add Python to PATH").
2. Mở thư mục dự án, bấm đúp `build_exe.bat` (hoặc chạy lệnh trong CMD).
3. Sau vài phút có file `dist\QuanLyBaiDoXe.exe`. Chép file này sang thư mục bất kỳ rồi bấm đúp để chạy;
   thư mục `data\` sẽ được tạo cạnh file .exe.
4. Máy nhận **không cần cài Python**. Nên kiểm tra trên một máy khác trước khi nộp.

Lệnh tương đương: `python -m PyInstaller --noconfirm --clean --onefile --windowed --name QuanLyBaiDoXe main.py`

> Lưu ý: file .exe phải được tạo trên Windows. Một số phần mềm diệt virus có thể cảnh báo nhầm với file PyInstaller;
> khi đó chọn "cho phép" hoặc nộp kèm bản chạy từ mã nguồn.

## 3. Hướng dẫn sử dụng nhanh
| Tab | Cách dùng |
|---|---|
| Sơ đồ bãi | Xem ô xanh (trống) / đỏ (có xe); bấm một ô để xem chi tiết. Quản trị viên thêm, đổi loại, xóa ô |
| Xe vào / ra | Nhập biển số (ví dụ `59A1-123.45`), chọn loại xe, bấm **Cho xe VÀO** hoặc **Cho xe RA** (hiện phí để xác nhận) |
| Lịch sử lượt gửi | Tìm theo từ khóa, trạng thái, loại xe, khoảng ngày; bấm tiêu đề cột để sắp xếp; sửa biển số, xóa (admin), xuất CSV |
| Vé tháng | Thêm, cập nhật, gia hạn, xóa (admin); dòng cam = sắp hết hạn |
| Thống kê | Tổng quan, biểu đồ doanh thu 7 ngày, xuất báo cáo JSON |
| Thời tiết | Bấm **Cập nhật từ API** để lấy dự báo 7 ngày (cần Internet); xem gợi ý vận hành khi trời mưa/nắng nóng |
| Tài khoản | (Quản trị viên) tạo tài khoản, đổi vai trò, xóa |

Menu **Tệp**: sao lưu, khôi phục từ sao lưu, xuất CSV/JSON, xem nhật ký. Phím **F5** làm mới dữ liệu.

## 4. Dữ liệu
| File trong `data/` | Nội dung |
|---|---|
| `slots.json`, `tickets.json`, `passes.json`, `accounts.json` | Dữ liệu chính |
| `weather.json` | Dữ liệu thời tiết lấy từ API Open-Meteo |
| `backup/` | Bản sao lưu tự động trước mỗi lần ghi đè (giữ 10 bản mỗi file) |
| `activity.log` | Nhật ký thao tác |

Muốn đưa dữ liệu về ban đầu: xóa thư mục `data/` rồi chạy lại, hoặc `python main.py --reset-data`.

## 5. Kiểm thử
```
python -m unittest discover -s tests -v
```
Kết quả mong đợi: `Ran 49 tests ... OK`. Các test API dùng phản hồi giả nên chạy được khi không có Internet.

## 6. Nguồn dữ liệu bên ngoài
Dự báo thời tiết: **Open-Meteo** (https://open-meteo.com) - API miễn phí, không cần khóa, dữ liệu theo giấy phép
CC BY 4.0 (bắt buộc ghi nguồn; dùng cho mục đích phi thương mại).

## 7. Lỗi thường gặp
| Hiện tượng | Cách xử lý |
|---|---|
| `No module named 'tkinter'` | Cài lại Python kèm Tcl/Tk (Linux: `sudo apt install python3-tk`) |
| Tab Thời tiết báo "Không kết nối được" | Kiểm tra Internet/tường lửa; ứng dụng vẫn dùng dữ liệu đã lưu |
| Báo file dữ liệu sai định dạng khi mở | Chọn "Có" để khôi phục từ bản sao lưu, hoặc xóa thư mục `data/` |
| `ModuleNotFoundError: services` | Chạy lệnh từ thư mục có `main.py` |
