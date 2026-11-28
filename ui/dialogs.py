"""Hộp thoại: tạo tài khoản, đổi mật khẩu, xem nhật ký."""
import tkinter as tk
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.account_manager import AuthError
from services.storage import StorageError
from ui.widgets import ROLE_TO_KEY, report_error


class _FormDialog(tk.Toplevel):
    """Khung chung: hộp thoại modal, bố cục grid."""

    def __init__(self, parent, title: str):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=config.COLOR_BG)
        self.resizable(False, False)
        self.transient(parent)
        self.body = ttk.Frame(self, padding=config.PAD * 2)
        self.body.grid(row=0, column=0, sticky="nsew")

    def add_entry(self, row: int, label: str, secret: bool = False) -> ttk.Entry:
        ttk.Label(self.body, text=label).grid(row=row, column=0, sticky="w", pady=3)
        entry = ttk.Entry(self.body, width=28, show="*" if secret else "")
        entry.grid(row=row, column=1, pady=3, padx=(8, 0))
        return entry

    def add_buttons(self, row: int, ok_text: str, ok_command) -> None:
        bar = ttk.Frame(self.body)
        bar.grid(row=row, column=0, columnspan=2, pady=(10, 0), sticky="e")
        ttk.Button(bar, text=ok_text, style="Primary.TButton",
                   command=ok_command).grid(row=0, column=0, padx=4)
        ttk.Button(bar, text="Hủy", command=self.destroy).grid(row=0, column=1)

    def show(self) -> None:
        self.bind("<Escape>", lambda _e: self.destroy())
        self.grab_set()
        self.wait_window(self)


class RegisterDialog(_FormDialog):
    """Tạo tài khoản. allow_role=True (quản trị viên) cho phép chọn vai trò."""

    def __init__(self, parent, accounts, allow_role: bool = False, actor: str = "guest"):
        super().__init__(parent, "Tạo tài khoản")
        self.accounts, self.actor, self.allow_role = accounts, actor, allow_role
        self.e_user = self.add_entry(0, "Tên đăng nhập:")
        self.e_pass = self.add_entry(1, "Mật khẩu:", secret=True)
        self.e_conf = self.add_entry(2, "Nhập lại mật khẩu:", secret=True)
        row = 3
        self.cb_role = None
        if allow_role:
            ttk.Label(self.body, text="Vai trò:").grid(row=row, column=0, sticky="w", pady=3)
            self.cb_role = ttk.Combobox(self.body, state="readonly", width=26,
                                        values=list(config.ROLE_LABELS.values()))
            self.cb_role.current(1)
            self.cb_role.grid(row=row, column=1, pady=3, padx=(8, 0))
            row += 1
        ttk.Label(self.body, style="Hint.TLabel", wraplength=300,
                  text=f"Tên đăng nhập 4–20 ký tự (chữ, số, _). "
                       f"Mật khẩu tối thiểu {config.MIN_PASSWORD_LEN} ký tự."
                  ).grid(row=row, column=0, columnspan=2, sticky="w", pady=(6, 0))
        self.add_buttons(row + 1, "Tạo tài khoản", self.submit)
        self.e_user.focus_set()
        self.created = None
        self.show()

    def submit(self) -> None:
        role = (ROLE_TO_KEY[self.cb_role.get()] if self.cb_role else config.ROLE_USER)
        try:
            self.created = self.accounts.register(
                self.e_user.get(), self.e_pass.get(), self.e_conf.get(), role)
        except (ValueError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.actor, "Tạo tài khoản",
                                f"{self.created.username} ({role})")
        messagebox.showinfo("Thành công",
                            f"Đã tạo tài khoản '{self.created.username}'.", parent=self)
        self.destroy()


class ChangePasswordDialog(_FormDialog):
    def __init__(self, parent, accounts, username: str):
        super().__init__(parent, "Đổi mật khẩu")
        self.accounts, self.username = accounts, username
        self.e_old = self.add_entry(0, "Mật khẩu hiện tại:", secret=True)
        self.e_new = self.add_entry(1, "Mật khẩu mới:", secret=True)
        self.e_conf = self.add_entry(2, "Nhập lại mật khẩu mới:", secret=True)
        self.add_buttons(3, "Đổi mật khẩu", self.submit)
        self.e_old.focus_set()
        self.show()

    def submit(self) -> None:
        try:
            self.accounts.change_password(self.username, self.e_old.get(),
                                          self.e_new.get(), self.e_conf.get())
        except (ValueError, AuthError, StorageError) as e:
            report_error(e, self)
            return
        activity_log.log_action(self.username, "Đổi mật khẩu")
        messagebox.showinfo("Thành công", "Đã đổi mật khẩu.", parent=self)
        self.destroy()


class LogDialog(_FormDialog):
    """Xem nhật ký thao tác (chỉ quản trị viên)."""

    def __init__(self, parent):
        super().__init__(parent, "Nhật ký thao tác")
        self.resizable(True, True)
        self.body.columnconfigure(0, weight=1)
        self.body.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        text = tk.Text(self.body, width=100, height=24, wrap="none", font=("Consolas", 9))
        ysb = ttk.Scrollbar(self.body, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=ysb.set)
        text.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        lines = activity_log.read_log()
        text.insert("1.0", "".join(lines) if lines else "(Chưa có nhật ký)")
        text.configure(state="disabled")
        text.see("end")
        ttk.Button(self.body, text="Đóng", command=self.destroy).grid(
            row=1, column=0, columnspan=2, sticky="e", pady=(8, 0))
        self.show()
