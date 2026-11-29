"""Tab 3: Lịch sử lượt gửi - tìm kiếm, lọc, sắp xếp, sửa, xóa, xuất CSV."""
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, simpledialog, ttk

import config
from services import activity_log
from services.exporter import export_tickets_csv
from services.storage import StorageError
from services.validators import validate_date
from ui.base_tab import BaseTab
from ui.widgets import (DatePicker, LABEL_TO_TYPE, TYPE_LABELS, clear_tree, fmt_dt,
                        fmt_money, make_tree, report_error, selected_id)

STATUS_OPTIONS = {"Tất cả": "", "Đang gửi": "in", "Đã ra": "out"}


class HistoryTab(BaseTab):
    COLUMNS = [("id", "Mã vé", 80, "center"), ("plate", "Biển số", 110, "center"),
               ("type", "Loại xe", 80, "center"), ("slot", "Ô", 55, "center"),
               ("tin", "Giờ vào", 130, "center"), ("tout", "Giờ ra", 130, "center"),
               ("min", "Phút", 60, "e"), ("fee", "Phí", 90, "e"), ("monthly", "Vé tháng", 70, "center")]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.current = []

        flt = ttk.LabelFrame(self, text="Tìm kiếm và lọc", padding=config.PAD)
        flt.grid(row=0, column=0, sticky="ew")
        ttk.Label(flt, text="Từ khóa (biển số / mã vé / ô):").grid(row=0, column=0, sticky="w")
        self.var_kw = tk.StringVar()
        e = ttk.Entry(flt, textvariable=self.var_kw, width=22)
        e.grid(row=1, column=0, padx=(0, 10))
        e.bind("<Return>", lambda _e: self.refresh())
        ttk.Label(flt, text="Trạng thái:").grid(row=0, column=1, sticky="w")
        self.cb_status = ttk.Combobox(flt, state="readonly", width=10, values=list(STATUS_OPTIONS))
        self.cb_status.current(0)
        self.cb_status.grid(row=1, column=1, padx=(0, 10))
        ttk.Label(flt, text="Loại xe:").grid(row=0, column=2, sticky="w")
        self.cb_type = ttk.Combobox(flt, state="readonly", width=10, values=["Tất cả"] + TYPE_LABELS)
        self.cb_type.current(0)
        self.cb_type.grid(row=1, column=2, padx=(0, 10))
        ttk.Label(flt, text="Vào từ ngày:").grid(row=0, column=3, sticky="w")
        self.dp_from = DatePicker(flt, allow_empty=True)
        self.dp_from.grid(row=1, column=3, padx=(0, 10))
        ttk.Label(flt, text="Đến ngày:").grid(row=0, column=4, sticky="w")
        self.dp_to = DatePicker(flt, allow_empty=True)
        self.dp_to.grid(row=1, column=4, padx=(0, 10))
        ttk.Button(flt, text="Tìm", style="Primary.TButton", command=self.refresh).grid(row=1, column=5, padx=2)
        ttk.Button(flt, text="Đặt lại", command=self.reset_filters).grid(row=1, column=6, padx=2)

        frame, self.tree = make_tree(self, self.COLUMNS, height=14)
        frame.grid(row=1, column=0, sticky="nsew", pady=config.PAD)

        bar = ttk.Frame(self)
        bar.grid(row=2, column=0, sticky="ew")
        bar.columnconfigure(0, weight=1)
        self.lbl_count = ttk.Label(bar, style="Hint.TLabel")
        self.lbl_count.grid(row=0, column=0, sticky="w")
        ttk.Button(bar, text="Sửa biển số", command=self.edit_plate).grid(row=0, column=1, padx=2)
        self.btn_del = ttk.Button(bar, text="Xóa lượt gửi", command=self.delete_ticket)
        self.btn_del.grid(row=0, column=2, padx=2)
        ttk.Button(bar, text="Xuất CSV", command=self.export_csv).grid(row=0, column=3, padx=2)
        if not self.is_admin:
            self.btn_del.configure(state="disabled")

    def reset_filters(self) -> None:
        self.var_kw.set("")
        self.cb_status.current(0)
        self.cb_type.current(0)
        self.dp_from.set(None)
        self.dp_to.set(None)
        self.refresh()

    def _read_filters(self):
        d_from, d_to = self.dp_from.get(), self.dp_to.get()
        date_from = validate_date(d_from) if d_from else None
        date_to = validate_date(d_to) if d_to else None
        if date_from and date_to and date_to < date_from:
            raise ValueError("'Đến ngày' không được trước 'Vào từ ngày'")
        type_label = self.cb_type.get()
        return dict(keyword=self.var_kw.get(),
                    status=STATUS_OPTIONS.get(self.cb_status.get(), ""),
                    vehicle_type=LABEL_TO_TYPE.get(type_label, ""),
                    date_from=date_from, date_to=date_to)

    def refresh(self) -> None:
        try:
            self.current = self.ctx.parking.search(**self._read_filters())
        except ValueError as e:
            report_error(e, self)
            return
        clear_tree(self.tree)
        now = datetime.now()
        for t in sorted(self.current, key=lambda x: x.time_in, reverse=True):
            tags = ("open",) if t.is_open else (("monthly",) if t.is_monthly else ())
            self.tree.insert("", "end", iid=t.ticket_id, tags=tags, values=(
                t.ticket_id, t.plate, config.VEHICLE_LABELS[t.vehicle_type], t.slot_id,
                fmt_dt(t.time_in), fmt_dt(t.time_out), t.minutes_parked(now),
                fmt_money(t.fee) if not t.is_open else "-",
                "Có" if t.is_monthly else ""))
        total_fee = sum(t.fee for t in self.current)
        self.lbl_count.configure(
            text=f"Hiển thị {len(self.current)}/{len(self.ctx.parking.tickets)} lượt gửi  |  "
                 f"Tổng phí đã thu: {fmt_money(total_fee)}   (xanh lá = đang gửi, xanh dương = vé tháng)")

    def _selected_ticket(self):
        tid = selected_id(self.tree)
        if tid is None:
            messagebox.showinfo("Chưa chọn", "Hãy chọn một dòng trong bảng.", parent=self)
            return None
        return self.ctx.parking.get_ticket(tid)

    def edit_plate(self) -> None:
        ticket = self._selected_ticket()
        if ticket is None:
            return
        new_plate = simpledialog.askstring("Sửa biển số", f"Biển số mới cho vé {ticket.ticket_id}:",
                                           initialvalue=ticket.plate, parent=self)
        if new_plate is None:
            return
        try:
            self.ctx.parking.update_ticket_plate(ticket.ticket_id, new_plate)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Sửa biển số",
                                f"{ticket.ticket_id}: {ticket.plate}")
        self.app.refresh_all()

    def delete_ticket(self) -> None:
        ticket = self._selected_ticket()
        if ticket is None:
            return
        extra = "\nXe đang trong bãi: ô đỗ sẽ được trả lại." if ticket.is_open else ""
        if not messagebox.askyesno("Xác nhận xóa",
                                   f"Xóa lượt gửi {ticket.ticket_id} (xe {ticket.plate})?{extra}",
                                   parent=self):
            return
        try:
            self.ctx.parking.delete_ticket(ticket.ticket_id)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xóa lượt gửi", ticket.ticket_id)
        self.app.refresh_all()

    def export_csv(self) -> None:
        if not self.current:
            messagebox.showinfo("Không có dữ liệu", "Danh sách đang trống, không có gì để xuất.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile=f"luot_gui_xe_{datetime.now():%Y%m%d_%H%M}.csv")
        if not path:
            return
        try:
            n = export_tickets_csv(self.current, path)
        except StorageError as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xuất CSV", f"{n} dòng -> {path}")
        messagebox.showinfo("Đã xuất", f"Đã xuất {n} dòng ra:\n{path}", parent=self)
