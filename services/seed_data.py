"""Sinh dữ liệu mẫu bằng module random (có seed để tái lập được)."""
import random
from datetime import datetime, timedelta
from typing import Optional

import config
from models.monthly_pass import MonthlyPass
from models.slot import ParkingSlot, STATUS_OCCUPIED
from models.ticket import ParkingTicket
from models.vehicle import create_vehicle

PROVINCE_CODES = ("59", "51", "50", "52", "60", "61", "29", "30", "43", "92")
FIRST_NAMES = ("Nguyễn Văn An", "Trần Thị Bình", "Lê Hoàng Cường", "Phạm Minh Đức",
               "Võ Thị Hoa", "Đặng Quốc Huy", "Bùi Thanh Lan", "Hồ Ngọc Mai")


def _make_plate(rnd: random.Random, used: set) -> str:
    while True:
        plate = (rnd.choice(PROVINCE_CODES) + rnd.choice("ABCDEFGHKLMN")
                 + str(rnd.randint(1, 9)) + f"{rnd.randint(0, 99999):05d}")
        if plate not in used:
            used.add(plate)
            return plate


def build_sample_data(seed: int = config.SEED_RANDOM,
                      now: Optional[datetime] = None) -> tuple:
    """Trả về (slots, tickets, passes) là các danh sách đối tượng, nhất quán với nhau."""
    rnd = random.Random(seed)
    now = (now or datetime.now()).replace(microsecond=0)
    used_plates: set = set()

    slots = [ParkingSlot(f"{zone}{i:02d}", zone, vtype)
             for zone, vtype, count in config.SEED_ZONES
             for i in range(1, count + 1)]
    by_type = {vt: [s for s in slots if s.vehicle_type == vt] for vt in config.VEHICLE_TYPES}

    # ----- Vé tháng: còn hạn, sắp hết hạn, đã hết hạn -----
    today = now.date()
    offsets = [(-10, 20), (-25, 5), (-60, -30), (-3, 27), (-15, 15)]
    types = ["motorbike", "car", "motorbike", "motorbike", "car"]
    passes = []
    for i, ((start_off, end_off), vt) in enumerate(zip(offsets, types), start=1):
        passes.append(MonthlyPass(
            f"P{i:03d}", _make_plate(rnd, used_plates), FIRST_NAMES[i - 1],
            f"09{rnd.randint(10000000, 99999999)}", vt,
            today + timedelta(days=start_off), today + timedelta(days=end_off)))

    # ----- Lượt gửi đã kết thúc trong 7 ngày gần nhất -----
    drafts = []
    for _ in range(45):
        vt = rnd.choices(config.VEHICLE_TYPES, weights=(6, 3, 1))[0]
        duration = rnd.randint(20, 600)
        time_in = now - timedelta(days=rnd.randint(0, 6),
                                  minutes=duration + rnd.randint(40, 400))
        time_out = time_in + timedelta(minutes=duration)
        slot = rnd.choice(by_type[vt])
        plate = _make_plate(rnd, used_plates)
        fee = create_vehicle(vt, plate).calc_fee(duration)
        drafts.append((time_in, time_out, vt, slot.slot_id, plate, fee))
    drafts.sort(key=lambda d: d[0])

    tickets = []
    for n, (t_in, t_out, vt, slot_id, plate, fee) in enumerate(drafts, start=1):
        tickets.append(ParkingTicket(f"T{n:05d}", plate, vt, slot_id, t_in, t_out, fee))

    # ----- Xe đang trong bãi (chiếm ô) -----
    n = len(tickets)
    plan = [("motorbike", 7), ("car", 3), ("bicycle", 2)]
    for vt, count in plan:
        for slot in by_type[vt][:count]:
            n += 1
            slot.status = STATUS_OCCUPIED
            tickets.append(ParkingTicket(
                f"T{n:05d}", _make_plate(rnd, used_plates), vt, slot.slot_id,
                now - timedelta(minutes=rnd.randint(10, 300))))
    # một xe có vé tháng còn hạn đang gửi (miễn phí)
    holder = passes[0]
    slot = next(s for s in by_type[holder.vehicle_type] if s.is_free)
    n += 1
    slot.status = STATUS_OCCUPIED
    tickets.append(ParkingTicket(f"T{n:05d}", holder.plate, holder.vehicle_type,
                                 slot.slot_id, now - timedelta(minutes=95),
                                 is_monthly=True))
    return slots, tickets, passes
