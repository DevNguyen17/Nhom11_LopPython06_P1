"""Kiểm thử tự động (unittest, không cần cài thêm thư viện).

Chạy:  python -m unittest discover -s tests -v
Mỗi test có mã TCxx tương ứng với bảng kiểm thử trong docs/BANG_KIEM_THU.md
"""
import json
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from models.vehicle import Bicycle, Car, Motorbike, Vehicle, create_vehicle  # noqa: E402
from services import validators as v  # noqa: E402
from services.account_manager import AccountManager, AuthError  # noqa: E402
from services.app_context import AppContext  # noqa: E402
from services.storage import JsonStorage, StorageError  # noqa: E402


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()


class TestStorage(TempDirCase):
    def test_tc01_file_not_exist(self):
        """TC01 - Đọc file chưa tồn tại -> danh sách rỗng, không lỗi."""
        st = JsonStorage(self.dir / "none.json", backup_dir=self.dir / "bk")
        self.assertEqual(st.load(), [])

    def test_tc02_empty_file(self):
        """TC02 - Đọc file rỗng -> danh sách rỗng."""
        p = self.dir / "empty.json"
        p.write_text("", encoding="utf-8")
        self.assertEqual(JsonStorage(p, backup_dir=self.dir / "bk").load(), [])

    def test_tc03_invalid_json(self):
        """TC03 - File sai định dạng JSON -> StorageError có thông báo rõ."""
        p = self.dir / "bad.json"
        p.write_text("{not json", encoding="utf-8")
        with self.assertRaises(StorageError) as cm:
            JsonStorage(p, backup_dir=self.dir / "bk").load()
        self.assertIn("sai định dạng", str(cm.exception))

    def test_tc04_save_load_roundtrip_unicode(self):
        """TC04 - Ghi rồi đọc lại giữ nguyên dữ liệu tiếng Việt."""
        st = JsonStorage(self.dir / "a.json", backup_dir=self.dir / "bk")
        data = [{"owner": "Nguyễn Văn Ân", "n": 1}]
        st.save(data)
        self.assertEqual(st.load(), data)

    def test_tc05_backup_and_restore(self):
        """TC05 - Ghi đè tạo bản sao lưu; khôi phục lấy lại dữ liệu cũ."""
        st = JsonStorage(self.dir / "a.json", backup_dir=self.dir / "bk")
        st.save([1])
        st.save([2])                       # lần 2 sao lưu bản [1]
        self.assertTrue(st.list_backups())
        st.restore_latest()
        self.assertEqual(st.load(), [1])

    def test_tc06_failed_write_keeps_old_data(self):
        """TC06 - Ghi lỗi giữa chừng (dữ liệu không serialize được) -> file cũ còn nguyên."""
        st = JsonStorage(self.dir / "a.json", backup_dir=self.dir / "bk")
        st.save([1, 2, 3])
        with self.assertRaises(TypeError):
            st.save([object()])
        self.assertEqual(st.load(), [1, 2, 3])

    def test_tc07_restore_without_backup(self):
        """TC07 - Khôi phục khi chưa có bản sao lưu -> StorageError."""
        st = JsonStorage(self.dir / "a.json", backup_dir=self.dir / "bk")
        with self.assertRaises(StorageError):
            st.restore_latest()


class TestValidators(unittest.TestCase):
    def test_tc08_plate_valid_and_normalized(self):
        """TC08 - Biển số hợp lệ được chuẩn hóa."""
        self.assertEqual(v.validate_plate("59-a1 123.45"), "59A112345")
        self.assertEqual(v.validate_plate("51F-123.45"), "51F12345")

    def test_tc09_plate_invalid(self):
        """TC09 - Biển số sai định dạng / rỗng bị từ chối."""
        for bad in ("abc", "", "5A112345", "59A1-12"):
            with self.assertRaises(ValueError, msg=bad):
                v.validate_plate(bad)

    def test_tc10_phone(self):
        """TC10 - Số điện thoại: hợp lệ và không hợp lệ (biên độ dài)."""
        self.assertEqual(v.validate_phone("0912345678"), "0912345678")
        for bad in ("12345", "091234567", "09123456789", "abcdefghij"):
            with self.assertRaises(ValueError, msg=bad):
                v.validate_phone(bad)

    def test_tc11_date(self):
        """TC11 - Ngày: sai định dạng, ngày không tồn tại (30/02), hợp lệ."""
        self.assertEqual(v.validate_date("2026-03-15"), date(2026, 3, 15))
        for bad in ("15/03/2026", "2026-02-30", "2026-13-01", ""):
            with self.assertRaises(ValueError, msg=bad):
                v.validate_date(bad)

    def test_tc12_username_password(self):
        """TC12 - Tên đăng nhập, mật khẩu ngắn bị từ chối."""
        with self.assertRaises(ValueError):
            v.validate_username("ab")
        with self.assertRaises(ValueError):
            v.validate_username("có dấu!")
        with self.assertRaises(ValueError):
            v.validate_password("123")
        self.assertEqual(v.validate_username("user_01"), "user_01")


class TestVehicleFee(unittest.TestCase):
    def test_tc13_abstract_class(self):
        """TC13 - Không tạo trực tiếp được lớp trừu tượng Vehicle."""
        with self.assertRaises(TypeError):
            Vehicle("59A112345")  # type: ignore[abstract]

    def test_tc14_motorbike_fee_boundaries(self):
        """TC14 - Phí xe máy: 0 phút, 60 phút, 61 phút, trần 1 ngày."""
        m = Motorbike("59A112345")
        self.assertEqual(m.calc_fee(0), 3000)       # tối thiểu 1 giờ
        self.assertEqual(m.calc_fee(60), 3000)
        self.assertEqual(m.calc_fee(61), 6000)      # làm tròn lên
        self.assertEqual(m.calc_fee(1440), 20000)   # chạm trần ngày
        self.assertEqual(m.calc_fee(1441), 40000)   # sang ngày thứ 2: trần 2 ngày

    def test_tc15_polymorphism(self):
        """TC15 - Đa hình: cùng calc_fee nhưng kết quả khác theo loại xe."""
        self.assertEqual(Car("51F12345").calc_fee(120), 20000)
        self.assertEqual(Bicycle("59A112345").calc_fee(500), 2000)
        self.assertIsInstance(create_vehicle("car", "51F12345"), Car)

    def test_tc16_negative_minutes_and_bad_type(self):
        """TC16 - Số phút âm và loại xe lạ bị từ chối."""
        with self.assertRaises(ValueError):
            Motorbike("59A112345").calc_fee(-5)
        with self.assertRaises(ValueError):
            create_vehicle("truck", "59A112345")


class TestParkingManager(TempDirCase):
    def setUp(self):
        super().setUp()
        self.ctx = AppContext(self.dir)
        self.pm = self.ctx.parking
        # Làm sạch để test độc lập với dữ liệu mẫu
        self.pm.tickets.clear()
        for s in self.pm.slots:
            s.status = "free"
        self.pm._commit()

    def test_tc17_check_in_out_flow(self):
        """TC17 - Xe vào -> ô đỏ; xe ra -> tính phí, ô xanh lại."""
        t0 = datetime(2026, 3, 1, 8, 0, 0)
        ticket = self.pm.check_in("59A1-123.45", "motorbike", now=t0)
        self.assertFalse(self.pm.get_slot(ticket.slot_id).is_free)
        out = self.pm.check_out("59A112345", now=t0 + timedelta(minutes=130))
        self.assertEqual(out.fee, 9000)             # 3 giờ x 3000
        self.assertTrue(self.pm.get_slot(ticket.slot_id).is_free)

    def test_tc18_duplicate_plate(self):
        """TC18 - Xe đang trong bãi không được vào lần nữa."""
        self.pm.check_in("59A112345", "motorbike")
        with self.assertRaises(ValueError):
            self.pm.check_in("59-A1 123.45", "motorbike")

    def test_tc19_lot_full(self):
        """TC19 - Hết chỗ -> báo lỗi rõ ràng."""
        n = self.pm.free_count("car")
        for i in range(n):
            self.pm.check_in(f"51F{10000 + i}", "car")
        with self.assertRaises(ValueError) as cm:
            self.pm.check_in("51F99999", "car")
        self.assertIn("hết chỗ", str(cm.exception))

    def test_tc20_checkout_not_found(self):
        """TC20 - Xe ra nhưng không có trong bãi."""
        with self.assertRaises(ValueError):
            self.pm.check_out("59A112345")

    def test_tc21_search_filters(self):
        """TC21 - Tìm kiếm theo biển số, trạng thái, loại xe, khoảng ngày."""
        t0 = datetime(2026, 3, 1, 8, 0, 0)
        self.pm.check_in("59A112345", "motorbike", now=t0)
        self.pm.check_in("51F12345", "car", now=t0 + timedelta(days=2))
        self.pm.check_out("59A112345", now=t0 + timedelta(hours=2))
        self.assertEqual(len(self.pm.search(keyword="51F")), 1)
        self.assertEqual(len(self.pm.search(status="in")), 1)
        self.assertEqual(len(self.pm.search(status="out")), 1)
        self.assertEqual(len(self.pm.search(vehicle_type="car")), 1)
        self.assertEqual(len(self.pm.search(date_from=date(2026, 3, 2))), 1)
        self.assertEqual(len(self.pm.search(keyword="zzz")), 0)

    def test_tc22_update_and_delete_ticket(self):
        """TC22 - Sửa biển số, xóa lượt gửi đang mở sẽ trả lại ô đỗ."""
        t = self.pm.check_in("59A112345", "motorbike")
        self.pm.update_ticket_plate(t.ticket_id, "59B100001")
        self.assertEqual(self.pm.get_ticket(t.ticket_id).plate, "59B100001")
        self.pm.delete_ticket(t.ticket_id)
        self.assertTrue(self.pm.get_slot(t.slot_id).is_free)
        self.assertIsNone(self.pm.get_ticket(t.ticket_id))

    def test_tc23_slot_crud_constraints(self):
        """TC23 - Thêm ô; không xóa được ô đang có xe."""
        new = self.pm.add_slot("a", "motorbike")
        self.assertEqual(new.slot_id, "A21")
        t = self.pm.check_in("59A112345", "motorbike")
        with self.assertRaises(ValueError):
            self.pm.delete_slot(t.slot_id)
        self.pm.delete_slot(new.slot_id)
        with self.assertRaises(ValueError):
            self.pm.add_slot("AB", "motorbike")

    def test_tc24_data_persisted_to_file(self):
        """TC24 - Dữ liệu ghi xuống file và nạp lại đúng sau khi khởi động lại."""
        self.pm.check_in("59A112345", "motorbike")
        ctx2 = AppContext(self.dir)
        self.assertIsNotNone(ctx2.parking.find_open_ticket("59A112345"))

    def test_tc25_revenue_stats(self):
        """TC25 - Thống kê doanh thu theo ngày và tình trạng ô."""
        t0 = datetime(2026, 3, 1, 8, 0, 0)
        self.pm.check_in("59A112345", "motorbike", now=t0)
        self.pm.check_out("59A112345", now=t0 + timedelta(hours=1))
        rev = self.pm.revenue_by_day(3, today=date(2026, 3, 1))
        self.assertEqual(rev[date(2026, 3, 1)], 3000)
        self.assertEqual(sum(rev.values()), 3000)
        used, total = self.pm.occupancy()["motorbike"]
        self.assertEqual((used, total), (0, 20))


class TestMonthlyPass(TempDirCase):
    def setUp(self):
        super().setUp()
        self.ctx = AppContext(self.dir)
        self.pass_mgr = self.ctx.passes
        self.pass_mgr.passes.clear()
        self.ctx.parking.tickets.clear()
        for s in self.ctx.parking.slots:
            s.status = "free"
        self.ctx.parking._commit()

    def test_tc26_add_pass_valid_invalid(self):
        """TC26 - Thêm vé tháng hợp lệ; SĐT sai và ngày sai bị từ chối."""
        p = self.pass_mgr.add("59A112345", "Nguyễn An", "0912345678", "motorbike", "2026-03-01")
        self.assertEqual(p.end_date, date(2026, 3, 30))
        with self.assertRaises(ValueError):
            self.pass_mgr.add("59B100001", "Bình", "123", "motorbike", "2026-03-01")
        with self.assertRaises(ValueError):
            self.pass_mgr.add("59B100001", "Bình", "0912345678", "motorbike", "2026-02-30")

    def test_tc27_overlapping_pass(self):
        """TC27 - Cùng biển số không được có hai vé chồng thời gian."""
        self.pass_mgr.add("59A112345", "An", "0912345678", "motorbike", "2026-03-01")
        with self.assertRaises(ValueError):
            self.pass_mgr.add("59A112345", "An", "0912345678", "motorbike", "2026-03-10")

    def test_tc28_update_delete_extend(self):
        """TC28 - Cập nhật, gia hạn và xóa vé tháng."""
        p = self.pass_mgr.add("59A112345", "An", "0912345678", "motorbike", "2026-03-01")
        self.pass_mgr.update(p.pass_id, "Bình", "0987654321", "motorbike",
                             "2026-03-01", "2026-03-20")
        self.assertEqual(self.pass_mgr.get(p.pass_id).owner, "Bình")
        with self.assertRaises(ValueError):          # ngày kết thúc trước ngày bắt đầu
            self.pass_mgr.update(p.pass_id, "Bình", "0987654321", "motorbike",
                                 "2026-03-10", "2026-03-01")
        before = self.pass_mgr.get(p.pass_id).end_date
        self.pass_mgr.extend(p.pass_id)
        self.assertGreater(self.pass_mgr.get(p.pass_id).end_date, before)
        self.pass_mgr.delete(p.pass_id)
        self.assertIsNone(self.pass_mgr.get(p.pass_id))

    def test_tc29_monthly_checkout_free(self):
        """TC29 - Xe có vé tháng còn hạn ra bãi miễn phí."""
        today = date.today()
        self.pass_mgr.add("59A112345", "An", "0912345678", "motorbike",
                          (today - timedelta(days=1)).isoformat())
        t0 = datetime.now() - timedelta(hours=5)
        ticket = self.ctx.parking.check_in("59A112345", "motorbike", now=t0)
        self.assertTrue(ticket.is_monthly)
        out = self.ctx.parking.check_out("59A112345")
        self.assertEqual(out.fee, 0)

    def test_tc30_expiring_warning(self):
        """TC30 - Cảnh báo vé sắp hết hạn trong 7 ngày."""
        today = date.today()
        self.pass_mgr.add("59A112345", "An", "0912345678", "motorbike",
                          (today - timedelta(days=27)).isoformat())   # còn ~2 ngày
        self.pass_mgr.add("51F12345", "Bình", "0912345679", "car",
                          today.isoformat())                          # còn 29 ngày
        self.assertEqual(len(self.pass_mgr.expiring()), 1)


class TestAccounts(TempDirCase):
    def setUp(self):
        super().setUp()
        self.am = AccountManager(JsonStorage(self.dir / "acc.json", backup_dir=self.dir / "bk"))

    def test_tc31_default_admin_login(self):
        """TC31 - Tạo sẵn admin; đăng nhập đúng thành công."""
        acc = self.am.login(config.DEFAULT_ADMIN_USERNAME, config.DEFAULT_ADMIN_PASSWORD)
        self.assertTrue(acc.is_admin)

    def test_tc32_wrong_password_and_unknown_user(self):
        """TC32 - Sai mật khẩu/tài khoản không tồn tại cùng một thông báo."""
        with self.assertRaises(AuthError) as c1:
            self.am.login("admin", "sai-mat-khau")
        with self.assertRaises(AuthError) as c2:
            self.am.login("khongco", "abcdef")
        self.assertEqual(str(c1.exception), str(c2.exception))
        with self.assertRaises(AuthError):
            self.am.login("", "")

    def test_tc33_register_rules(self):
        """TC33 - Đăng ký: trùng tên, mật khẩu không khớp, mật khẩu ngắn."""
        self.am.register("nhanvien1", "matkhau1", "matkhau1")
        with self.assertRaises(ValueError):
            self.am.register("NhanVien1", "matkhau1", "matkhau1")
        with self.assertRaises(ValueError):
            self.am.register("nhanvien2", "matkhau1", "khac")
        with self.assertRaises(ValueError):
            self.am.register("nhanvien3", "123", "123")

    def test_tc34_password_not_plaintext(self):
        """TC34 - File tài khoản không chứa mật khẩu thô."""
        self.am.register("nhanvien1", "matkhau-bi-mat", "matkhau-bi-mat")
        text = (self.dir / "acc.json").read_text(encoding="utf-8")
        self.assertNotIn("matkhau-bi-mat", text)
        self.assertIn("password_hash", json.loads(text)[0])

    def test_tc35_change_password(self):
        """TC35 - Đổi mật khẩu: sai mật khẩu cũ bị từ chối; đúng thì đăng nhập được mật khẩu mới."""
        self.am.register("nhanvien1", "matkhau1", "matkhau1")
        with self.assertRaises(AuthError):
            self.am.change_password("nhanvien1", "sai", "matkhau2", "matkhau2")
        self.am.change_password("nhanvien1", "matkhau1", "matkhau2", "matkhau2")
        self.assertEqual(self.am.login("nhanvien1", "matkhau2").username, "nhanvien1")
        with self.assertRaises(AuthError):
            self.am.login("nhanvien1", "matkhau1")

    def test_tc36_role_constraints(self):
        """TC36 - Không xóa/hạ quyền admin cuối cùng, không tự xóa mình."""
        with self.assertRaises(ValueError):
            self.am.set_role("admin", config.ROLE_USER)
        with self.assertRaises(ValueError):
            self.am.delete("admin", "admin")
        self.am.register("nhanvien1", "matkhau1", "matkhau1")
        self.am.delete("nhanvien1", "admin")
        self.assertIsNone(self.am.find("nhanvien1"))


class TestAppContext(TempDirCase):
    def test_tc37_recreate_sample_data_and_restore(self):
        """TC37 - Tạo lại dữ liệu mẫu khi file bị xóa; khôi phục từ sao lưu."""
        ctx = AppContext(self.dir)
        n = len(ctx.parking.slots)
        self.assertGreater(n, 0)
        (self.dir / "slots.json").unlink()
        ctx2 = AppContext(self.dir)
        self.assertEqual(len(ctx2.parking.slots), n)
        ctx2.backup_all()
        ctx2.parking.slots.clear()
        ctx2.parking._commit()                 # ghi đè -> có bản sao lưu bản đầy đủ
        ctx2.restore_all()
        self.assertTrue(ctx2.parking.slots)

    def test_tc38_sample_data_consistent(self):
        """TC38 - Dữ liệu mẫu nhất quán: ô có xe <-> vé đang mở."""
        ctx = AppContext(self.dir)
        occupied = {s.slot_id for s in ctx.parking.slots if not s.is_free}
        open_slots = {t.slot_id for t in ctx.parking.tickets if t.is_open}
        self.assertEqual(occupied, open_slots)


if __name__ == "__main__":
    unittest.main(verbosity=2)
