# BẢNG KIỂM THỬ TỰ ĐỘNG (giai đoạn 1)

Chạy: `python -m unittest discover -s tests -v` (không cần cài thêm thư viện).

Kết quả ghi lại từ lần chạy thực tế: **49/49 test đạt**.

| Mã | Chức năng | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|
| TC01 | Đọc file | File JSON chưa tồn tại | Trả về danh sách rỗng, không lỗi | Đúng như mong đợi | Đạt |
| TC02 | Đọc file | File JSON rỗng (0 byte) | Trả về danh sách rỗng | Đúng như mong đợi | Đạt |
| TC03 | Đọc file | File chứa `{not json` | StorageError: 'sai định dạng JSON (dòng, cột)' | Đúng như mong đợi | Đạt |
| TC04 | Ghi/đọc file | Ghi `Nguyễn Văn Ân` rồi đọc lại | Dữ liệu tiếng Việt giữ nguyên | Đúng như mong đợi | Đạt |
| TC05 | Sao lưu/khôi phục | Ghi 2 lần rồi `restore_latest()` | Có bản sao lưu; khôi phục về dữ liệu cũ | Đúng như mong đợi | Đạt |
| TC06 | Ghi an toàn | Ghi dữ liệu không serialize được | Ném lỗi, file cũ còn nguyên | Đúng như mong đợi | Đạt |
| TC07 | Khôi phục | Khôi phục khi chưa có bản sao lưu | StorageError có thông báo rõ | Đúng như mong đợi | Đạt |
| TC08 | Regex biển số | `59-a1 123.45`, `51F-123.45` | Chuẩn hóa thành `59A112345`, `51F12345` | Đúng như mong đợi | Đạt |
| TC09 | Regex biển số | `abc`, rỗng, `5A112345`, `59A1-12` | ValueError cho từng trường hợp | Đúng như mong đợi | Đạt |
| TC10 | Regex SĐT | `0912345678` / `12345`, 9 số, 11 số, chữ | Hợp lệ / ValueError | Đúng như mong đợi | Đạt |
| TC11 | Kiểm tra ngày | `2026-03-15` / `15/03/2026`, `2026-02-30`, `2026-13-01`, rỗng | Hợp lệ / ValueError | Đúng như mong đợi | Đạt |
| TC12 | Tên đăng nhập, mật khẩu | `ab`, `có dấu!`, mật khẩu `123` | ValueError; `user_01` hợp lệ | Đúng như mong đợi | Đạt |
| TC13 | OOP | Tạo trực tiếp `Vehicle(...)` | TypeError (lớp trừu tượng) | Đúng như mong đợi | Đạt |
| TC14 | Phí xe máy (biên) | 0, 60, 61, 1440, 1441 phút | 3.000 / 3.000 / 6.000 / 20.000 / 40.000 đ | Đúng như mong đợi | Đạt |
| TC15 | Đa hình | Xe ô tô 120 phút; xe đạp 500 phút | 20.000 đ; 2.000 đ; đúng lớp Car | Đúng như mong đợi | Đạt |
| TC16 | Phí (không hợp lệ) | Số phút âm; loại xe `truck` | ValueError | Đúng như mong đợi | Đạt |
| TC17 | Xe vào/ra | Vào 08:00, ra sau 130 phút (xe máy) | Phí 9.000 đ; ô đỗ chuyển Trống | Đúng như mong đợi | Đạt |
| TC18 | Xe vào (trùng) | Xe đang trong bãi vào lần nữa | ValueError | Đúng như mong đợi | Đạt |
| TC19 | Xe vào (hết chỗ) | Lấp đầy ô ô tô rồi cho thêm 1 xe | ValueError 'hết chỗ' | Đúng như mong đợi | Đạt |
| TC20 | Xe ra | Biển số không có trong bãi | ValueError | Đúng như mong đợi | Đạt |
| TC21 | Tìm kiếm/lọc | Từ khóa, trạng thái, loại xe, khoảng ngày, từ khóa không tồn tại | Số kết quả đúng; không khớp -> 0 | Đúng như mong đợi | Đạt |
| TC22 | Cập nhật/xóa lượt gửi | Sửa biển số; xóa vé đang mở | Biển số đổi; ô đỗ được trả lại | Đúng như mong đợi | Đạt |
| TC23 | CRUD ô đỗ | Thêm ô khu `a`; xóa ô có xe; khu `AB` | Ô `A21`; xóa ô có xe bị chặn; `AB` bị từ chối | Đúng như mong đợi | Đạt |
| TC24 | Lưu file | Cho xe vào rồi khởi tạo lại AppContext | Vé vẫn còn sau khi nạp lại | Đúng như mong đợi | Đạt |
| TC25 | Thống kê | 1 lượt xe máy 1 giờ | Doanh thu ngày = 3.000 đ; 0/20 ô có xe | Đúng như mong đợi | Đạt |
| TC26 | Thêm vé tháng | Hợp lệ; SĐT `123`; ngày `2026-02-30` | Hết hạn tự tính +29 ngày; hai ca sau ValueError | Đúng như mong đợi | Đạt |
| TC27 | Ràng buộc vé tháng | Cùng biển số, khoảng thời gian chồng nhau | ValueError | Đúng như mong đợi | Đạt |
| TC28 | Sửa/gia hạn/xóa vé | Cập nhật; ngày kết thúc < bắt đầu; gia hạn; xóa | Thành công / ValueError / hạn mới lớn hơn / xóa được | Đúng như mong đợi | Đạt |
| TC29 | Vé tháng | Xe có vé tháng còn hạn ra bãi sau 5 giờ | Phí = 0, `is_monthly = True` | Đúng như mong đợi | Đạt |
| TC30 | Cảnh báo hạn | Vé còn ~2 ngày và vé còn 29 ngày | Chỉ 1 vé bị cảnh báo | Đúng như mong đợi | Đạt |
| TC31 | Đăng nhập | `admin` / mật khẩu mặc định | Đăng nhập được, vai trò Quản trị viên | Đúng như mong đợi | Đạt |
| TC32 | Đăng nhập (sai) | Sai mật khẩu; tài khoản không tồn tại; để trống | AuthError, cùng một thông báo cho 2 ca đầu | Đúng như mong đợi | Đạt |
| TC33 | Tạo tài khoản | Trùng tên; mật khẩu không khớp; mật khẩu 3 ký tự | ValueError cho từng ca | Đúng như mong đợi | Đạt |
| TC34 | Bảo mật | Đăng ký rồi đọc `accounts.json` | Không có mật khẩu thô, có `password_hash` | Đúng như mong đợi | Đạt |
| TC35 | Đổi mật khẩu | Sai mật khẩu cũ; đúng mật khẩu cũ | AuthError; sau đó đăng nhập bằng mật khẩu mới | Đúng như mong đợi | Đạt |
| TC36 | Phân quyền | Hạ quyền/xóa admin cuối; tự xóa mình; xóa user khác | ValueError / xóa được user khác | Đúng như mong đợi | Đạt |
| TC37 | Dữ liệu mẫu | Xóa `slots.json` rồi mở lại; sao lưu, ghi đè, khôi phục | Dữ liệu mẫu được tạo lại; khôi phục được | Đúng như mong đợi | Đạt |
| TC38 | Dữ liệu mẫu | Đối chiếu ô 'có xe' với vé đang mở | Hai tập hợp trùng nhau | Đúng như mong đợi | Đạt |
| TC39 | API: phân tích phản hồi | Phản hồi hợp lệ 3 ngày | 3 ngày đúng ngày, nhiệt độ, lượng mưa, mô tả | Đúng như mong đợi | Đạt |
| TC40 | API: làm sạch dữ liệu | Ngày sai (30/02), giá trị null, 99°C, mưa âm | Bỏ 4 ngày lỗi, giữ 1 ngày hợp lệ | Đúng như mong đợi | Đạt |
| TC41 | API: thiếu dữ liệu | Thiếu trường `precipitation_sum`; thiếu `daily`; toàn giá trị null | WeatherError nêu tên trường thiếu | Đúng như mong đợi | Đạt |
| TC42 | API: lỗi HTTP | Máy chủ trả mã 500 | WeatherError có mã 500 | Đúng như mong đợi | Đạt |
| TC43 | API: mất mạng | `URLError` (không kết nối) | Thông báo kết nối, không crash | Đúng như mong đợi | Đạt |
| TC44 | API: hết thời gian chờ | `TimeoutError` và `URLError(TimeoutError)` | Thông báo hết thời gian chờ | Đúng như mong đợi | Đạt |
| TC45 | API: dữ liệu sai | HTML thay vì JSON; byte không phải UTF-8 | WeatherError | Đúng như mong đợi | Đạt |
| TC46 | API: lưu JSON | Gọi API (giả) rồi lưu, đọc lại | `weather.json` có nguồn, thời điểm, 3 ngày; URL đúng tham số, có timeout | Đúng như mong đợi | Đạt |
| TC47 | API: file cache | Chưa có file; file sai cấu trúc; file sai JSON | `([], None)` / `StorageError` | Đúng như mong đợi | Đạt |
| TC48 | API: gợi ý vận hành | Mưa 5,0 mm; 36°C; 4,9 mm | Cảnh báo mưa; nắng nóng; thời tiết thuận lợi (kiểm tra biên) | Đúng như mong đợi | Đạt |
| TC49 | API: mã thời tiết | Mã 0, 95, 12345, None | Trời quang; Dông; Không rõ; Không rõ | Đúng như mong đợi | Đạt |

# BẢNG KIỂM THỬ GIAO DIỆN (làm thủ công - nhóm tự điền)

Phần giao diện cần chạy trực tiếp trên máy có Tkinter. Mỗi người trong nhóm chạy và điền cột **Kết quả thực tế** và **Trạng thái**.

| Mã | Thao tác | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|
| UI01 | Mở `python main.py`, nhập `admin` / mật khẩu mặc định | Vào cửa sổ chính, thấy 6 tab (có tab Tài khoản) |  |  |
| UI02 | Đăng nhập sai mật khẩu 5 lần liên tiếp | Có thông báo từng lần; lần 5 nút Đăng nhập bị khóa 15 giây |  |  |
| UI03 | Tạo tài khoản `nhanvien1` ở màn hình đăng nhập, rồi đăng nhập | Chỉ có 5 tab, không có tab Tài khoản; nút Xóa/Thêm vé tháng bị khóa |  |  |
| UI04 | Tab Xe vào/ra: nhập `59A1-123.45`, chọn Xe máy, bấm VÀO | Có phiếu bên phải, ô trên Sơ đồ bãi chuyển đỏ, thanh trạng thái cập nhật |  |  |
| UI05 | Bấm VÀO lần nữa với cùng biển số | Hộp thoại cảnh báo 'đang ở trong bãi', ứng dụng không dừng |  |  |
| UI06 | Nhập biển số `abc`, bấm VÀO | Cảnh báo định dạng biển số kèm ví dụ đúng |  |  |
| UI07 | Bấm RA với biển số vừa vào | Hộp thoại xác nhận phí; chọn Có -> phiếu ra, ô chuyển xanh |  |  |
| UI08 | Tab Sơ đồ bãi: bấm vào một ô đỏ | Ô có viền vàng; khung bên phải hiện biển số, giờ vào |  |  |
| UI09 | Kéo thay đổi kích thước cửa sổ | Sơ đồ ô tự xuống dòng, bảng co giãn, không mất nút |  |  |
| UI10 | Tab Lịch sử: tìm `59A`, lọc 'Đã ra', chọn khoảng ngày | Bảng chỉ còn dòng phù hợp; số lượng và tổng phí cập nhật |  |  |
| UI11 | Bấm tiêu đề cột Phí / Giờ vào | Bảng sắp xếp đúng thứ tự số / thời gian |  |  |
| UI12 | Chọn một dòng, bấm Sửa biển số; nhập biển số sai | Cảnh báo, dữ liệu không đổi |  |  |
| UI13 | Admin: chọn dòng, bấm Xóa lượt gửi | Có hộp thoại xác nhận; sau khi xóa bảng cập nhật |  |  |
| UI14 | Tab Vé tháng: thêm vé với SĐT `123` | Cảnh báo SĐT không hợp lệ |  |  |
| UI15 | Thêm vé hợp lệ; chọn dòng; Cập nhật; Gia hạn; Xóa | Mỗi thao tác cập nhật bảng và file `passes.json` |  |  |
| UI16 | Tick 'Chỉ vé sắp hết hạn' | Chỉ còn các dòng màu cam |  |  |
| UI17 | Tab Thống kê | Thấy tổng quan, biểu đồ cột 7 ngày, danh sách vé sắp hết hạn |  |  |
| UI18 | Menu Tệp -> Sao lưu; sửa hỏng `data/tickets.json`; mở lại app | App hỏi khôi phục từ bản sao lưu, không crash |  |  |
| UI19 | Menu Tệp -> Xuất CSV; mở file bằng Excel | Tiếng Việt hiển thị đúng |  |  |
| UI20 | Menu Tài khoản -> Đổi mật khẩu; Đăng xuất; đăng nhập lại | Đổi được; đăng nhập bằng mật khẩu mới |  |  |
| UI21 | Bấm nút X của cửa sổ chính | Hộp thoại xác nhận thoát |  |  |
| UI22 | Xóa thư mục `data/` rồi chạy lại | Dữ liệu mẫu và tài khoản admin được tạo lại |  |  |
| UI23 | Tab Thời tiết: bấm **Cập nhật từ API** (có Internet) | Có 7 dòng dự báo, gợi ý vận hành, nút tạm khóa khi đang tải, giao diện không đứng |  |  |
| UI24 | Tắt Internet rồi bấm **Cập nhật từ API** | Hộp cảnh báo không kết nối; vẫn hiển thị dữ liệu đã lưu |  |  |
| UI25 | `python main.py --fetch-weather` | In bảng dự báo và tạo `data/weather.json` (có Internet) |  |  |
