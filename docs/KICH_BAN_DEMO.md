# Kịch bản demo báo cáo tiến độ (khoảng 8-10 phút)

1. **Giới thiệu (1 phút):** đề tài 18, phạm vi giai đoạn 1, cấu trúc thư mục, sơ đồ lớp (`docs/MO_TA_LOP.md`).
2. **Khởi động (1 phút):** `python main.py` -> đăng nhập sai một lần (thấy thông báo) -> đăng nhập `admin`.
3. **Sơ đồ bãi (1 phút):** ô xanh/đỏ, bấm một ô đỏ xem chi tiết, kéo co giãn cửa sổ.
4. **Xe vào/ra (2 phút):** cho xe vào (`59A1-123.45`), thử vào lại (báo lỗi), nhập biển `abc` (báo lỗi Regex),
   cho xe ra (hộp thoại xác nhận phí), xem sơ đồ đổi màu.
5. **Tìm kiếm và lịch sử (1 phút):** lọc theo biển số, trạng thái, khoảng ngày; sắp xếp theo cột; xuất CSV.
6. **Vé tháng (1 phút):** thêm vé, gia hạn, thấy màu cam (sắp hết hạn); xe có vé tháng ra bãi phí 0 đ.
7. **API thời tiết (1 phút):** tab Thời tiết -> Cập nhật từ API -> xem 7 ngày và gợi ý; ngắt mạng -> báo lỗi nhưng vẫn dùng dữ liệu đã lưu.
7b. **Phân quyền (1 phút):** đăng xuất, tạo tài khoản thường -> chỉ thấy 5 tab, nút quản trị bị khóa.
8. **Độ ổn định (1 phút):** sửa hỏng `tickets.json` -> mở lại -> ứng dụng đề nghị khôi phục từ sao lưu.
9. **Kiểm thử (30 giây):** `python -m unittest discover -s tests -v` -> 49/49 đạt; mở `docs/BANG_KIEM_THU.md`.
10. **Kế hoạch giai đoạn 2:** Crawl/API, thống kê nâng cao, đóng gói `.exe`, báo cáo Word/PDF.
