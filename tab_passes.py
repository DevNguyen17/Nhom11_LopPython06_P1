"""Tab 4: Vé tháng - CRUD, tìm kiếm, gia hạn, cảnh báo sắp hết hạn."""
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.storage import StorageError
from ui.base_tab import BaseTab
from ui.widgets import (DatePicker, LABEL_TO_TYPE, TYPE_LABELS, clear_tree, fmt_date,
                        fmt_money, make_tree, report_error, selected_id)


class PassesTab(BaseTab):
    COLUMNS = [("id", "Mã vé", 65, "center"), ("plate", "Biển số", 105, "center"),
               ("owner", "Chủ xe", 140, "w"), ("phone", "Điện thoại", 100, "center"),
               ("type", "Loại xe", 70, "center"), ("start", "Bắt đầu", 90, "center"),
               ("end", "Hết hạn", 90, "center"), ("left", "Còn lại", 90, "center")]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.editing_id = None

        form = ttk.LabelFrame(self, text="Thông tin vé tháng", padding=config.PAD * 2)
        form.grid(row=0, column=0, sticky="nsw", padx=(0, config.PAD))
        self.var_id, self.var_plate, self.var_owner, self.var_phone = (tk.StringVar() for _ in range(4))
        rows = [("Mã vé:", self.var_id), ("Biển số:", self.var_plate),
                ("Họ tên chủ xe:", self.var_owner), ("Số điện thoại:", self.var_phone)]
        self.entries = {}
        for r, (text, var) in enumerate(rows):
            ttk.Label(form, text=text).grid(row=r, column=0, sticky="w", pady=3)
            ent = ttk.Entry(form, textvariable=var, width=24)
            ent.grid(row=r, column=1, pady=3, padx=(8, 0))
            self.entries[text] = ent
        self.entries["Mã vé:"].configure(state="readonly")
        ttk.Label(form, text="Loại xe:").grid(row=4, column=0, sticky="w", pady=3)
        self.cb_type = ttk.Combobox(form, state="readonly", values=TYPE_LABELS, width=22)
        self.cb_type.current(0)
        self.cb_type.grid(row=4, column=1, pady=3, padx=(8, 0))
        self.cb_type.bind("<<ComboboxSelected>>", lambda _e: self._update_price())
        ttk.Label(form, text="Ngày bắt đầu:").grid(row=5, column=0, sticky="w", pady=3)
        self.dp_start = DatePicker(form, initial=date.today())
        self.dp_start.grid(row=5, column=1, sticky="w", pady=3, padx=(8, 0))
        ttk.Label(form, text="Ngày hết hạn:").grid(row=6, column=0, sticky="w", pady=3)
        self.dp_end = DatePicker(form, allow_empty=True)
        self.dp_end.grid(row=6, column=1, sticky="w", pady=3, padx=(8, 0))
        ttk.Label(form, style="Hint.TLabel", wraplength=260,
                  text=f"Để trống ngày hết hạn: tự tính {config.MONTHLY_DAYS} ngày."
                  ).grid(row=7, column=0, columnspan=2, sticky="w")
        self.lbl_price = ttk.Label(form, font=config.FONT_BOLD)
        self.lbl_price.grid(row=8, column=0, columnspan=2, sticky="w", pady=(4, 8))

        self.btn_add = ttk.Button(form, text="Thêm vé mới", style="Primary.TButton", command=self.add)
        self.btn_upd = ttk.Button(form, text="Cập nhật vé đã chọn", command=self.update)
        self.btn_ext = ttk.Button(form, text=f"Gia hạn +{config.MONTHLY_DAYS} ngày", command=self.extend)
        self.btn_del = ttk.Button(form, text="Xóa vé đã chọn", command=self.delete)
        self.btn_clr = ttk.Button(form, text="Làm mới form", command=self.clear_form)
        for r, b in enumerate((self.btn_add, self.btn_upd, self.btn_ext, self.btn_del, self.btn_clr), start=9):
            b.grid(row=r, column=0, columnspan=2, sticky="ew", pady=2)
        self.admin_widgets = [self.btn_add, self.btn_upd, self.btn_ext, self.btn_del,
                              self.cb_type, self.entries["Biển số:"], self.entries["Họ tên chủ xe:"],
                              self.entries["Số điện thoại:"]]
        if not self.is_admin:
            for w in self.admin_widgets:
                w.configure(state="disabled")
            self.dp_start.set_state("disabled")
            self.dp_end.set_state("disabled")

        right = ttk.Frame(self)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        bar = ttk.Frame(right)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, config.PAD))
        ttk.Label(bar, text="Tìm (biển số / tên / SĐT / mã):").grid(row=0, column=0)
        self.var_kw = tk.StringVar()
        ent = ttk.Entry(bar, textvariable=self.var_kw, width=20)
        ent.grid(row=0, column=1, padx=4)
        ent.bind("<Return>", lambda _e: self.refresh())
        self.cb_filter = ttk.Combobox(bar, state="readonly", width=10, values=["Mọi loại"] + TYPE_LABELS)
        self.cb_filter.current(0)
        self.cb_filter.grid(row=0, column=2, padx=4)
        self.var_expiring = tk.BooleanVar()
        ttk.Checkbutton(bar, text="Chỉ vé sắp hết hạn", variable=self.var_expiring,
                        command=self.refresh).grid(row=0, column=3, padx=4)
        ttk.Button(bar, text="Tìm", command=self.refresh).grid(row=0, column=4)
        frame, self.tree = make_tree(right, self.COLUMNS, height=14)
        frame.grid(row=1, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.lbl_count = ttk.Label(right, style="Hint.TLabel")
        self.lbl_count.grid(row=2, column=0, sticky="w", pady=(4, 0))
        self._update_price()

    # ---------- Hiển thị ----------
    def _update_price(self) -> None:
        vt = LABEL_TO_TYPE[self.cb_type.get()]
        self.lbl_price.configure(text=f"Giá vé tháng: {fmt_money(config.MONTHLY_PRICE[vt])}")

    def refresh(self) -> None:
        pm = self.ctx.passes
        passes = pm.search(self.var_kw.get(), self.var_expiring.get(),
                           LABEL_TO_TYPE.get(self.cb_filter.get(), ""))
        clear_tree(self.tree)
        for p in passes:
            if not p.is_active():
                tag, left = "expired", "Hết hạn" if p.end_date < date.today() else "Chưa hiệu lực"
            elif pm.is_expiring(p):
                tag, left = "expiring", f"{p.days_left()} ngày"
            else:
                tag, left = "", f"{p.days_left()} ngày"
            self.tree.insert("", "end", iid=p.pass_id, tags=(tag,) if tag else (), values=(
                p.pass_id, p.plate, p.owner, p.phone, config.VEHICLE_LABELS[p.vehicle_type],
                fmt_date(p.start_date), fmt_date(p.end_date), left))
        self.lbl_count.configure(
            text=f"{len(passes)}/{len(pm.passes)} vé  |  cam = sắp hết hạn (≤ {config.PASS_WARNING_DAYS} ngày), "
                 f"xám = hết hạn")

    def clear_form(self) -> None:
        self.editing_id = None
        self.entries["Biển số:"].configure(state="normal" if self.is_admin else "disabled")
        for var in (self.var_id, self.var_plate, self.var_owner, self.var_phone):
            var.set("")
        self.cb_type.current(0)
        self.dp_start.set(date.today())
        self.dp_end.set(None)
        self._update_price()
        self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event=None) -> None:
        pid = selected_id(self.tree)
        p = self.ctx.passes.get(pid) if pid else None
        if p is None:
            return
        self.editing_id = p.pass_id
        self.var_id.set(p.pass_id)
        self.var_plate.set(p.plate)
        self.var_owner.set(p.owner)
        self.var_phone.set(p.phone)
        self.cb_type.set(config.VEHICLE_LABELS[p.vehicle_type])
        self.dp_start.set(p.start_date)
        self.dp_end.set(p.end_date)
        self._update_price()
        self.entries["Biển số:"].configure(state="readonly")  # biển số không đổi khi cập nhật

    # ---------- CRUD ----------
    def _done(self, action: str, detail: str) -> None:
        activity_log.log_action(self.account.username, action, detail)
        self.app.refresh_all(f"{action}: {detail}")

    def add(self) -> None:
        if self.editing_id:
            messagebox.showinfo("Đang xem vé", "Bấm 'Làm mới form' trước khi thêm vé mới.", parent=self)
            return
        try:
            p = self.ctx.passes.add(self.var_plate.get(), self.var_owner.get(), self.var_phone.get(),
                                    LABEL_TO_TYPE[self.cb_type.get()], self.dp_start.get(),
                                    self.dp_end.get())
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        messagebox.showinfo("Thành công", f"Đã thêm vé {p.pass_id}. Thu phí: "
                            f"{fmt_money(config.MONTHLY_PRICE[p.vehicle_type])}", parent=self)
        self.clear_form()
        self._done("Thêm vé tháng", p.pass_id)

    def update(self) -> None:
        if not self.editing_id:
            messagebox.showinfo("Chưa chọn vé", "Hãy chọn một vé trong bảng để cập nhật.", parent=self)
            return
        try:
            self.ctx.passes.update(self.editing_id, self.var_owner.get(), self.var_phone.get(),
                                   LABEL_TO_TYPE[self.cb_type.get()], self.dp_start.get(),
                                   self.dp_end.get())
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        self._done("Cập nhật vé tháng", self.editing_id)

    def extend(self) -> None:
        if not self.editing_id:
            messagebox.showinfo("Chưa chọn vé", "Hãy chọn một vé trong bảng để gia hạn.", parent=self)
            return
        try:
            p = self.ctx.passes.extend(self.editing_id)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        self.on_select()
        self._done("Gia hạn vé tháng", f"{p.pass_id} đến {fmt_date(p.end_date)}")

    def delete(self) -> None:
        if not self.editing_id:
            messagebox.showinfo("Chưa chọn vé", "Hãy chọn một vé trong bảng để xóa.", parent=self)
            return
        if not messagebox.askyesno("Xác nhận xóa", f"Xóa vé tháng {self.editing_id}?", parent=self):
            return
        pid = self.editing_id
        try:
            self.ctx.passes.delete(pid)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        self.clear_form()
        self._done("Xóa vé tháng", pid)
