"""Tab 6 (chỉ Quản trị viên): quản lý tài khoản và phân quyền."""
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.storage import StorageError
from ui.base_tab import BaseTab
from ui.dialogs import RegisterDialog
from ui.widgets import clear_tree, make_tree, report_error, selected_id


class AccountsTab(BaseTab):
    COLUMNS = [("user", "Tên đăng nhập", 180, "w"), ("role", "Vai trò", 140, "center"),
               ("created", "Ngày tạo", 160, "center")]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        frame, self.tree = make_tree(self, self.COLUMNS, height=12)
        frame.grid(row=0, column=0, sticky="nsew")
        bar = ttk.Frame(self)
        bar.grid(row=1, column=0, sticky="e", pady=(config.PAD, 0))
        ttk.Button(bar, text="Tạo tài khoản", style="Primary.TButton",
                   command=self.create).grid(row=0, column=0, padx=3)
        ttk.Button(bar, text="Đổi vai trò", command=self.toggle_role).grid(row=0, column=1, padx=3)
        ttk.Button(bar, text="Xóa tài khoản", command=self.delete).grid(row=0, column=2, padx=3)

    def refresh(self) -> None:
        clear_tree(self.tree)
        for a in self.ctx.accounts.accounts:
            self.tree.insert("", "end", iid=a.username,
                             values=(a.username, a.role_label, a.created_at))

    def _selected(self):
        name = selected_id(self.tree)
        if name is None:
            messagebox.showinfo("Chưa chọn", "Hãy chọn một tài khoản trong bảng.", parent=self)
        return name

    def create(self) -> None:
        RegisterDialog(self, self.ctx.accounts, allow_role=True, actor=self.account.username)
        self.refresh()

    def toggle_role(self) -> None:
        name = self._selected()
        if name is None:
            return
        acc = self.ctx.accounts.find(name)
        new_role = config.ROLE_USER if acc.is_admin else config.ROLE_ADMIN
        if not messagebox.askyesno("Xác nhận đổi vai trò",
                                   f"Đổi '{name}' thành {config.ROLE_LABELS[new_role]}?", parent=self):
            return
        try:
            self.ctx.accounts.set_role(name, new_role)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Đổi vai trò", f"{name} -> {new_role}")
        self.refresh()

    def delete(self) -> None:
        name = self._selected()
        if name is None:
            return
        if not messagebox.askyesno("Xác nhận xóa", f"Xóa tài khoản '{name}'?", parent=self):
            return
        try:
            self.ctx.accounts.delete(name, self.account.username)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xóa tài khoản", name)
        self.refresh()
