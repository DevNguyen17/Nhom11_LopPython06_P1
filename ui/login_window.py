"""LoginWindow: màn hình đăng nhập / tạo tài khoản."""
import tkinter as tk
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.account_manager import AuthError
from ui.dialogs import RegisterDialog
from ui.styles import apply_style
from ui.widgets import report_error

MAX_FAILS = 5
LOCK_SECONDS = 15


class LoginWindow(tk.Tk):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.account = None           # đặt khi đăng nhập thành công
        self.fails = 0
        self.title(f"Đăng nhập - {config.APP_NAME}")
        self.resizable(False, False)
        apply_style(self)

        body = ttk.Frame(self, padding=config.PAD * 4)
        body.grid(row=0, column=0)
        ttk.Label(body, text=config.APP_NAME, style="Title.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 14))
        ttk.Label(body, text="Tên đăng nhập:").grid(row=1, column=0, sticky="w", pady=4)
        self.var_user = tk.StringVar()
        self.e_user = ttk.Entry(body, textvariable=self.var_user, width=26)
        self.e_user.grid(row=1, column=1, pady=4, padx=(8, 0))
        ttk.Label(body, text="Mật khẩu:").grid(row=2, column=0, sticky="w", pady=4)
        self.var_pass = tk.StringVar()
        self.e_pass = ttk.Entry(body, textvariable=self.var_pass, show="*", width=26)
        self.e_pass.grid(row=2, column=1, pady=4, padx=(8, 0))
        self.var_show = tk.BooleanVar()
        ttk.Checkbutton(body, text="Hiện mật khẩu", variable=self.var_show,
                        command=self._toggle_show).grid(row=3, column=1, sticky="w", padx=(8, 0))
        self.btn_login = ttk.Button(body, text="Đăng nhập", style="Primary.TButton", command=self.login)
        self.btn_login.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 4))
        ttk.Button(body, text="Tạo tài khoản mới", command=self.register).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=2)
        ttk.Button(body, text="Thoát", command=self.destroy).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=2)

        self.bind("<Return>", lambda _e: self.login())
        self.e_user.focus_set()
        self.eval("tk::PlaceWindow . center")

    def _toggle_show(self) -> None:
        self.e_pass.configure(show="" if self.var_show.get() else "*")

    def login(self) -> None:
        if str(self.btn_login["state"]) == "disabled":
            return
        try:
            account = self.ctx.accounts.login(self.var_user.get(), self.var_pass.get())
        except AuthError as e:
            self.fails += 1
            activity_log.log_action(self.var_user.get().strip() or "?", "Đăng nhập thất bại")
            self.var_pass.set("")
            if self.fails >= MAX_FAILS:
                self._lock()
            else:
                messagebox.showerror("Đăng nhập thất bại",
                                     f"{e}\n(Còn {MAX_FAILS - self.fails} lần thử)", parent=self)
            return
        self.account = account
        self.destroy()

    def _lock(self) -> None:
        self.btn_login.configure(state="disabled")
        messagebox.showwarning("Tạm khóa", f"Nhập sai {MAX_FAILS} lần. "
                               f"Vui lòng chờ {LOCK_SECONDS} giây.", parent=self)
        self.after(LOCK_SECONDS * 1000, self._unlock)

    def _unlock(self) -> None:
        self.fails = 0
        self.btn_login.configure(state="normal")

    def register(self) -> None:
        dlg = RegisterDialog(self, self.ctx.accounts, allow_role=False)
        if dlg.created:
            self.var_user.set(dlg.created.username)
            self.e_pass.focus_set()
