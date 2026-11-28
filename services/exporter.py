"""Xuất báo cáo ra file CSV / JSON."""
import csv
import json
from datetime import datetime

import config
from services.storage import StorageError


def export_tickets_csv(tickets: list, path) -> int:
    """Xuất danh sách lượt gửi ra CSV (UTF-8 có BOM để Excel đọc đúng tiếng Việt)."""
    header = ["Mã vé", "Biển số", "Loại xe", "Ô đỗ", "Giờ vào", "Giờ ra",
              "Số phút", "Phí (VNĐ)", "Vé tháng"]
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            for t in tickets:
                writer.writerow([
                    t.ticket_id, t.plate, config.VEHICLE_LABELS[t.vehicle_type],
                    t.slot_id, t.time_in.strftime(config.DATETIME_FMT),
                    t.time_out.strftime(config.DATETIME_FMT) if t.time_out else "",
                    t.minutes_parked(), t.fee, "Có" if t.is_monthly else "Không"])
    except PermissionError as e:
        raise StorageError("Không có quyền ghi file xuất báo cáo") from e
    except OSError as e:
        raise StorageError(f"Không xuất được file: {e}") from e
    return len(tickets)


def export_summary_json(parking, passes, path) -> None:
    """Xuất báo cáo tổng hợp ra JSON."""
    report = {
        "generated_at": datetime.now().strftime(config.DATETIME_FMT),
        "summary": parking.summary(),
        "occupancy": {vt: {"used": u, "total": t}
                      for vt, (u, t) in parking.occupancy().items()},
        "revenue_last_7_days": {d.isoformat(): amount
                                for d, amount in parking.revenue_by_day(7).items()},
        "expiring_passes": [p.to_dict() for p in passes.expiring()],
    }
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    except PermissionError as e:
        raise StorageError("Không có quyền ghi file xuất báo cáo") from e
    except OSError as e:
        raise StorageError(f"Không xuất được file: {e}") from e
