"""Tab 1: Sơ đồ bãi đỗ (Canvas) + quản lý ô đỗ."""
import tkinter as tk
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.storage import StorageError
from ui.base_tab import BaseTab
from ui.slot_canvas import SlotCanvas
from ui.widgets import LABEL_TO_TYPE, TYPE_LABELS, fmt_dt, fmt_money, report_error


class SlotsTab(BaseTab):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.selected_id = None
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Chú thích màu
        legend = ttk.Frame(self)
        legend.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, config.PAD))
        for col, (color, text) in enumerate(((config.COLOR_FREE, "Trống"),
                                             (config.COLOR_OCCUPIED, "Có xe"),
                                             (config.COLOR_SELECTED, "Đang chọn"))):
            tk.Label(legend, bg=color, width=2).grid(row=0, column=col * 2, padx=(0, 4))
            ttk.Label(legend, text=text).grid(row=0, column=col * 2 + 1, padx=(0, 14))
        ttk.Label(legend, style="Hint.TLabel",
                  text="Bấm vào một ô để xem chi tiết").grid(row=0, column=6)

        # Sơ đồ
        holder = ttk.Frame(self)
        holder.grid(row=1, column=0, sticky="nsew")
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)
        self.canvas = SlotCanvas(holder, on_select=self.on_select)
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        # Bảng bên phải
        side = ttk.Frame(self)
        side.grid(row=1, column=1, sticky="ns", padx=(config.PAD, 0))
        info_box = ttk.LabelFrame(side, text="Thông tin ô đỗ", padding=config.PAD)
        info_box.grid(row=0, column=0, sticky="ew")
        self.info = tk.Text(info_box, width=32, height=9, wrap="word", state="disabled",
                            font=config.FONT_MAIN, bg="white", relief="flat")
        self.info.grid(row=0, column=0)

        admin_box = ttk.LabelFrame(side, text="Quản lý ô đỗ (Quản trị viên)", padding=config.PAD)
        admin_box.grid(row=1, column=0, sticky="ew", pady=(config.PAD, 0))
        ttk.Label(admin_box, text="Khu (1 chữ cái):").grid(row=0, column=0, sticky="w")
        self.var_zone = tk.StringVar()
        self.e_zone = ttk.Entry(admin_box, textvariable=self.var_zone, width=6)
        self.e_zone.grid(row=0, column=1, sticky="w", padx=4, pady=2)
        ttk.Label(admin_box, text="Loại xe:").grid(row=1, column=0, sticky="w")
        self.cb_type = ttk.Combobox(admin_box, state="readonly", values=TYPE_LABELS, width=12)
        self.cb_type.current(0)
        self.cb_type.grid(row=1, column=1, sticky="w", padx=4, pady=2)
        self.btn_add = ttk.Button(admin_box, text="Thêm ô vào khu", command=self.add_slot)
        self.btn_type = ttk.Button(admin_box, text="Đổi loại ô đã chọn", command=self.change_type)
        self.btn_del = ttk.Button(admin_box, text="Xóa ô đã chọn", command=self.delete_slot)
        for r, b in enumerate((self.btn_add, self.btn_type, self.btn_del), start=2):
            b.grid(row=r, column=0, columnspan=2, sticky="ew", pady=2)
        if not self.is_admin:
            for w in (self.e_zone, self.cb_type, self.btn_add, self.btn_type, self.btn_del):
                w.configure(state="disabled")

    def refresh(self) -> None:
        self.canvas.draw(self.ctx.parking.slots)
        if self.selected_id and self.ctx.parking.get_slot(self.selected_id) is None:
            self.selected_id = None
            self.canvas.selected = None
        self._show_info()

    def on_select(self, slot_id: str) -> None:
        self.selected_id = slot_id
        self._show_info()

    def _show_info(self) -> None:
        lines = ["Chưa chọn ô nào."]
        slot = self.ctx.parking.get_slot(self.selected_id) if self.selected_id else None
        if slot:
            lines = [f"Ô: {slot.slot_id}  (khu {slot.zone})",
                     f"Loại xe: {config.VEHICLE_LABELS[slot.vehicle_type]}",
                     f"Trạng thái: {'Trống' if slot.is_free else 'Có xe'}"]
            ticket = self.ctx.parking.open_ticket_of_slot(slot.slot_id)
            if ticket:
                lines += ["", f"Biển số: {ticket.plate}", f"Mã vé: {ticket.ticket_id}",
                          f"Giờ vào: {fmt_dt(ticket.time_in)}",
                          f"Đã gửi: {ticket.minutes_parked()} phút",
                          "Vé tháng: Có (miễn phí)" if ticket.is_monthly else
                          "Vé lượt: tính phí khi ra"]
        self.info.configure(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("1.0", "\n".join(lines))
        self.info.configure(state="disabled")

    # ---------- Thao tác quản trị ----------
    def add_slot(self) -> None:
        try:
            slot = self.ctx.parking.add_slot(self.var_zone.get(),
                                             LABEL_TO_TYPE[self.cb_type.get()])
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Thêm ô đỗ", slot.slot_id)
        self.app.refresh_all(f"Đã thêm ô {slot.slot_id}")

    def change_type(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Chưa chọn ô", "Hãy bấm chọn một ô trên sơ đồ trước.", parent=self)
            return
        try:
            self.ctx.parking.update_slot_type(self.selected_id, LABEL_TO_TYPE[self.cb_type.get()])
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Đổi loại ô", self.selected_id)
        self.app.refresh_all()

    def delete_slot(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Chưa chọn ô", "Hãy bấm chọn một ô trên sơ đồ trước.", parent=self)
            return
        if not messagebox.askyesno("Xác nhận xóa",
                                   f"Xóa ô {self.selected_id}? Thao tác không thể hoàn tác.",
                                   parent=self):
            return
        try:
            self.ctx.parking.delete_slot(self.selected_id)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xóa ô đỗ", self.selected_id)
        self.selected_id = None
        self.canvas.selected = None
        self.app.refresh_all()
