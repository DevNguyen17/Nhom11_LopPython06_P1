"""Tab 2: Xe vào / xe ra."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.storage import StorageError
from ui.base_tab import BaseTab
from ui.widgets import fmt_dt, fmt_money, report_error


class GateTab(BaseTab):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        form = ttk.LabelFrame(self, text="Thông tin xe", padding=config.PAD * 2)
        form.grid(row=0, column=0, sticky="nsw", padx=(0, config.PAD))
        ttk.Label(form, text="Biển số xe:").grid(row=0, column=0, sticky="w")
        self.var_plate = tk.StringVar()
        self.e_plate = ttk.Entry(form, textvariable=self.var_plate, width=22,
                                 font=("Segoe UI", 12))
        self.e_plate.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(2, 10))
        self.e_plate.bind("<Return>", lambda _e: self.on_check_in())

        ttk.Label(form, text="Loại xe:").grid(row=2, column=0, sticky="w")
        self.var_type = tk.StringVar(value="motorbike")
        for col, vt in enumerate(config.VEHICLE_TYPES):
            ttk.Radiobutton(form, text=config.VEHICLE_LABELS[vt], value=vt,
                            variable=self.var_type).grid(row=3, column=col, sticky="w", padx=(0, 8))

        self.var_confirm = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="Xác nhận phí trước khi cho xe ra",
                        variable=self.var_confirm).grid(row=4, column=0, columnspan=3,
                                                        sticky="w", pady=(10, 4))
        ttk.Button(form, text="Cho xe VÀO", style="Primary.TButton",
                   command=self.on_check_in).grid(row=5, column=0, columnspan=3,
                                                  sticky="ew", pady=(8, 4))
        ttk.Button(form, text="Cho xe RA", style="Primary.TButton",
                   command=self.on_check_out).grid(row=6, column=0, columnspan=3, sticky="ew")
        self.lbl_free = ttk.Label(form, style="Hint.TLabel", justify="left")
        self.lbl_free.grid(row=7, column=0, columnspan=3, sticky="w", pady=(14, 0))

        right = ttk.LabelFrame(self, text="Phiếu / nhật ký ca làm việc", padding=config.PAD)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        self.txt = tk.Text(right, wrap="word", state="disabled", font=("Consolas", 10),
                           bg="white")
        ysb = ttk.Scrollbar(right, orient="vertical", command=self.txt.yview)
        self.txt.configure(yscrollcommand=ysb.set)
        self.txt.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        ttk.Button(right, text="Xóa màn hình", command=self._clear_text).grid(
            row=1, column=0, sticky="e", pady=(6, 0))

    def refresh(self) -> None:
        pm = self.ctx.parking
        self.lbl_free.configure(text="Chỗ còn trống:\n" + "\n".join(
            f"  {config.VEHICLE_LABELS[vt]}: {pm.free_count(vt)}" for vt in config.VEHICLE_TYPES))

    def _write(self, text: str) -> None:
        self.txt.configure(state="normal")
        self.txt.insert("end", text + "\n" + "-" * 44 + "\n")
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def _clear_text(self) -> None:
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")

    def on_check_in(self) -> None:
        try:
            t = self.ctx.parking.check_in(self.var_plate.get(), self.var_type.get())
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xe vào", f"{t.plate} -> {t.slot_id}")
        self._write(f"XE VÀO  [{t.ticket_id}]\nBiển số : {t.plate}\n"
                    f"Loại xe : {config.VEHICLE_LABELS[t.vehicle_type]}\n"
                    f"Ô đỗ    : {t.slot_id}\nGiờ vào : {fmt_dt(t.time_in)}\n"
                    f"Vé tháng: {'Có' if t.is_monthly else 'Không'}")
        self.var_plate.set("")
        self.e_plate.focus_set()
        self.app.refresh_all(f"Xe {t.plate} vào ô {t.slot_id}")

    def on_check_out(self) -> None:
        pm = self.ctx.parking
        now = datetime.now()
        try:
            ticket, minutes, fee = pm.preview_check_out(self.var_plate.get(), now)
            if self.var_confirm.get():
                ok = messagebox.askyesno(
                    "Xác nhận cho xe ra",
                    f"Xe {ticket.plate} đã gửi {minutes} phút.\n"
                    f"Phí cần thu: {fmt_money(fee)}"
                    f"{' (vé tháng)' if ticket.is_monthly else ''}\n\nCho xe ra?",
                    parent=self)
                if not ok:
                    return
            done = pm.check_out(self.var_plate.get(), now)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xe ra", f"{done.plate}, phí {done.fee}")
        self._write(f"XE RA  [{done.ticket_id}]\nBiển số : {done.plate}\n"
                    f"Ô đỗ    : {done.slot_id}\nGiờ vào : {fmt_dt(done.time_in)}\n"
                    f"Giờ ra  : {fmt_dt(done.time_out)}\nĐã gửi  : {minutes} phút\n"
                    f"PHÍ     : {fmt_money(done.fee)}")
        self.var_plate.set("")
        self.e_plate.focus_set()
        self.app.refresh_all(f"Xe {done.plate} ra, thu {fmt_money(done.fee)}")
