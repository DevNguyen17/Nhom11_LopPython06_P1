"""ParkingManager: lớp quản lý nghiệp vụ chính của bãi đỗ xe."""
from datetime import date, datetime, timedelta
from typing import Optional

import config
from models.slot import ParkingSlot, STATUS_FREE, STATUS_OCCUPIED
from models.ticket import ParkingTicket
from models.vehicle import create_vehicle
from services import validators as v
from services.pass_manager import PassManager
from services.storage import JsonStorage, StorageError


class ParkingManager:
    def __init__(self, slot_storage: JsonStorage, ticket_storage: JsonStorage,
                 pass_manager: PassManager):
        self.slot_storage = slot_storage
        self.ticket_storage = ticket_storage
        self.pass_manager = pass_manager
        self.slots = []
        self.tickets = []
        self.reload()

    # ---------- Đọc / ghi ----------
    def reload(self) -> None:
        self.slots = [ParkingSlot.from_dict(d) for d in self.slot_storage.load()]
        self.tickets = [ParkingTicket.from_dict(d) for d in self.ticket_storage.load()]

    def _commit(self) -> None:
        """Ghi cả hai file; nếu lỗi thì nạp lại từ file để bộ nhớ không lệch dữ liệu."""
        try:
            self.ticket_storage.save([t.to_dict() for t in self.tickets])
            self.slot_storage.save([s.to_dict() for s in self.slots])
        except StorageError:
            try:
                self.reload()
            except StorageError:
                pass
            raise

    def _next_ticket_id(self) -> str:
        nums = [int(t.ticket_id[1:]) for t in self.tickets if t.ticket_id[1:].isdigit()]
        return f"T{(max(nums) + 1) if nums else 1:05d}"

    # ---------- Truy vấn cơ bản ----------
    def get_slot(self, slot_id: str) -> Optional[ParkingSlot]:
        return next((s for s in self.slots if s.slot_id == slot_id), None)

    def get_ticket(self, ticket_id: str) -> Optional[ParkingTicket]:
        return next((t for t in self.tickets if t.ticket_id == ticket_id), None)

    def find_open_ticket(self, plate: str) -> Optional[ParkingTicket]:
        return next((t for t in self.tickets if t.is_open and t.plate == plate), None)

    def open_ticket_of_slot(self, slot_id: str) -> Optional[ParkingTicket]:
        return next((t for t in self.tickets if t.is_open and t.slot_id == slot_id), None)

    def free_count(self, vehicle_type: str) -> int:
        return sum(1 for s in self.slots if s.is_free and s.vehicle_type == vehicle_type)

    # ---------- Xe vào ----------
    def check_in(self, raw_plate: str, vehicle_type: str,
                 now: Optional[datetime] = None) -> ParkingTicket:
        plate = v.validate_plate(raw_plate)
        vehicle_type = v.validate_vehicle_type(vehicle_type)
        now = (now or datetime.now()).replace(microsecond=0)

        if self.find_open_ticket(plate):
            raise ValueError(f"Xe {plate} đang ở trong bãi, không thể nhận thêm lần nữa")

        monthly = self.pass_manager.find_active(plate, now.date())
        if monthly and monthly.vehicle_type != vehicle_type:
            raise ValueError(
                f"Vé tháng của xe {plate} đăng ký loại "
                f"'{config.VEHICLE_LABELS[monthly.vehicle_type]}', "
                f"không khớp loại xe đã chọn")

        slot = next((s for s in sorted(self.slots, key=lambda s: s.slot_id)
                     if s.is_free and s.vehicle_type == vehicle_type), None)
        if slot is None:
            raise ValueError(f"Bãi đã hết chỗ cho loại "
                             f"'{config.VEHICLE_LABELS[vehicle_type]}'")

        ticket = ParkingTicket(self._next_ticket_id(), plate, vehicle_type,
                               slot.slot_id, now, is_monthly=monthly is not None)
        slot.status = STATUS_OCCUPIED
        self.tickets.append(ticket)
        self._commit()
        return ticket

    # ---------- Xe ra ----------
    def preview_check_out(self, raw_plate: str, now: Optional[datetime] = None) -> tuple:
        """Tính trước (vé, số phút, phí) mà chưa ghi dữ liệu."""
        plate = v.validate_plate(raw_plate)
        ticket = self.find_open_ticket(plate)
        if ticket is None:
            raise ValueError(f"Không tìm thấy xe {plate} trong bãi")
        now = (now or datetime.now()).replace(microsecond=0)
        minutes = max(0, int((now - ticket.time_in).total_seconds() // 60))
        if ticket.is_monthly:
            fee = 0
        else:
            fee = create_vehicle(ticket.vehicle_type, plate).calc_fee(minutes)  # đa hình
        return ticket, minutes, fee

    def check_out(self, raw_plate: str, now: Optional[datetime] = None) -> ParkingTicket:
        ticket, _, fee = self.preview_check_out(raw_plate, now)
        ticket.time_out = (now or datetime.now()).replace(microsecond=0)
        ticket.fee = fee
        slot = self.get_slot(ticket.slot_id)
        if slot is not None:
            slot.status = STATUS_FREE
        self._commit()
        return ticket

    # ---------- Tìm kiếm / lọc ----------
    def search(self, keyword: str = "", status: str = "", vehicle_type: str = "",
               date_from: Optional[date] = None, date_to: Optional[date] = None) -> list:
        """Tìm theo từ khóa (biển số/mã vé/ô), trạng thái, loại xe, khoảng ngày vào."""
        kw = (keyword or "").strip().upper()
        kw_plate = v.normalize_plate(keyword or "")
        result = []
        for t in self.tickets:
            if kw and not (kw in t.ticket_id or kw in t.slot_id
                           or (kw_plate and kw_plate in t.plate)):
                continue
            if status == "in" and not t.is_open:
                continue
            if status == "out" and t.is_open:
                continue
            if vehicle_type and t.vehicle_type != vehicle_type:
                continue
            if date_from and t.time_in.date() < date_from:
                continue
            if date_to and t.time_in.date() > date_to:
                continue
            result.append(t)
        return result

    # ---------- Cập nhật / xóa lượt gửi ----------
    def update_ticket_plate(self, ticket_id: str, new_plate: str) -> ParkingTicket:
        ticket = self.get_ticket(ticket_id)
        if ticket is None:
            raise ValueError("Không tìm thấy lượt gửi cần sửa")
        plate = v.validate_plate(new_plate)
        other = self.find_open_ticket(plate)
        if ticket.is_open and other is not None and other is not ticket:
            raise ValueError(f"Biển số {plate} đang có xe khác trong bãi")
        ticket.plate = plate
        self._commit()
        return ticket

    def delete_ticket(self, ticket_id: str) -> None:
        ticket = self.get_ticket(ticket_id)
        if ticket is None:
            raise ValueError("Không tìm thấy lượt gửi cần xóa")
        if ticket.is_open:                      # ràng buộc: trả lại ô đỗ
            slot = self.get_slot(ticket.slot_id)
            if slot is not None:
                slot.status = STATUS_FREE
        self.tickets.remove(ticket)
        self._commit()

    # ---------- CRUD ô đỗ ----------
    def add_slot(self, zone: str, vehicle_type: str) -> ParkingSlot:
        zone = v.validate_required(zone, "tên khu").upper()
        if not (len(zone) == 1 and zone.isalpha()):
            raise ValueError("Tên khu là một chữ cái, ví dụ A")
        vehicle_type = v.validate_vehicle_type(vehicle_type)
        nums = [int(s.slot_id[1:]) for s in self.slots
                if s.zone == zone and s.slot_id[1:].isdigit()]
        slot = ParkingSlot(f"{zone}{(max(nums) + 1) if nums else 1:02d}", zone, vehicle_type)
        v.validate_slot_id(slot.slot_id)
        self.slots.append(slot)
        self._commit()
        return slot

    def update_slot_type(self, slot_id: str, vehicle_type: str) -> ParkingSlot:
        slot = self.get_slot(slot_id)
        if slot is None:
            raise ValueError("Không tìm thấy ô đỗ")
        if not slot.is_free:
            raise ValueError("Không thể đổi loại xe của ô đang có xe")
        slot.vehicle_type = v.validate_vehicle_type(vehicle_type)
        self._commit()
        return slot

    def delete_slot(self, slot_id: str) -> None:
        slot = self.get_slot(slot_id)
        if slot is None:
            raise ValueError("Không tìm thấy ô đỗ")
        if not slot.is_free:
            raise ValueError(f"Ô {slot_id} đang có xe, không thể xóa")
        self.slots.remove(slot)
        self._commit()

    # ---------- Thống kê ----------
    def occupancy(self) -> dict:
        """{loại xe: (số ô có xe, tổng số ô)}"""
        result = {}
        for vt in config.VEHICLE_TYPES:
            total = sum(1 for s in self.slots if s.vehicle_type == vt)
            used = sum(1 for s in self.slots if s.vehicle_type == vt and not s.is_free)
            result[vt] = (used, total)
        return result

    def revenue_by_day(self, days: int = 7, today: Optional[date] = None) -> dict:
        """{ngày: doanh thu} cho `days` ngày gần nhất (tính theo ngày xe ra)."""
        today = today or date.today()
        result = {today - timedelta(days=i): 0 for i in range(days - 1, -1, -1)}
        for t in self.tickets:
            if t.time_out and t.time_out.date() in result:
                result[t.time_out.date()] += t.fee
        return result

    def summary(self) -> dict:
        closed = [t for t in self.tickets if not t.is_open]
        return {
            "total_tickets": len(self.tickets),
            "in_lot": sum(1 for t in self.tickets if t.is_open),
            "closed": len(closed),
            "monthly_tickets": sum(1 for t in self.tickets if t.is_monthly),
            "revenue_total": sum(t.fee for t in closed),
        }
