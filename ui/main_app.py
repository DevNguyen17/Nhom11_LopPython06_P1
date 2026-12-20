"""MainApp: cửa sổ chính sau khi đăng nhập (Menu + Notebook + thanh trạng thái)."""
import platform
import sys
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

import config
from services import activity_log
from services.exporter import export_summary_json, export_tickets_csv
from services.storage import StorageError
from ui.dialogs import ChangePasswordDialog, LogDialog
from ui.styles import apply_style
from ui.tab_accounts import AccountsTab
from ui.tab_gate import GateTab
from ui.tab_history import HistoryTab
from ui.tab_passes import PassesTab
from ui.tab_slots import SlotsTab
from ui.tab_stats import StatsTab
from ui.tab_weather import WeatherTab
from ui.widgets import report_error


class MainApp(tk.Tk):
    def __init__(self, ctx, account):
        super().__init__()
        self.ctx, self.account = ctx, account
        self.logged_out = False
        self.title(f"{config.APP_NAME} - {account.username} ({account.role_label})")
        self.geometry("1150x700")
        self.minsize(980, 600)
        apply_style(self)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=config.PAD, pady=(config.PAD, 0))
        self.tabs = [("Sơ đồ bãi", SlotsTab), ("Xe vào / ra", GateTab),
                     ("Lịch sử lượt gửi", HistoryTab), ("Vé tháng", PassesTab),
                     ("Thống kê", StatsTab), ("Thời tiết", WeatherTab)]
        if account.is_admin:                       # phân quyền: chỉ quản trị viên thấy tab này
            self.tabs.append(("Tài khoản", AccountsTab))
        self.tab_widgets = []
        for title, cls in self.tabs:
            tab = cls(self.notebook, self)
            self.notebook.add(tab, text=title)
            self.tab_widgets.append(tab)

        self.var_status = tk.StringVar()
        ttk.Label(self, textvariable=self.var_status, relief="sunken", anchor="w",
                  padding=(config.PAD, 2)).grid(row=1, column=0, sticky="ew", padx=config.PAD,
                                                pady=config.PAD)
        self._build_menu()
        self.protocol("WM_DELETE_WINDOW", self.on_exit)
        self.bind("<F5>", lambda _e: self.refresh_all())
        self.refresh_all()
        self.set_status(f"Xin chào {account.username}")
        activity_log.log_action(account.username, "Đăng nhập", account.role)
        self._warn_expiring()

    # ---------- Menu ----------
    def _build_menu(self) -> None:
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Làm mới dữ liệu (F5)", command=self.refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="Sao lưu dữ liệu ngay", command=self.backup_now)
        file_menu.add_command(label="Khôi phục từ bản sao lưu...", command=self.restore_backup)
        file_menu.add_separator()
        file_menu.add_command(label="Xuất tất cả lượt gửi ra CSV...", command=self.export_all_csv)
        file_menu.add_command(label="Xuất báo cáo tổng hợp JSON...", command=self.export_json)
        file_menu.add_command(label="Xem nhật ký thao tác", command=lambda: LogDialog(self))
        file_menu.add_separator()
        file_menu.add_command(label="Thoát", command=self.on_exit)
        menubar.add_cascade(label="Tệp", menu=file_menu)
        if not self.account.is_admin:             # người dùng thường: khóa các chức năng quản trị
            for label in ("Khôi phục từ bản sao lưu...", "Xem nhật ký thao tác"):
                file_menu.entryconfig(label, state="disabled")

        acc_menu = tk.Menu(menubar, tearoff=0)
        acc_menu.add_command(label="Đổi mật khẩu...", command=self.change_password)
        acc_menu.add_command(label="Đăng xuất", command=self.logout)
        menubar.add_cascade(label="Tài khoản", menu=acc_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Thông tin hệ thống", command=self.show_sysinfo)
        help_menu.add_command(label="Giới thiệu", command=self.show_about)
        menubar.add_cascade(label="Trợ giúp", menu=help_menu)
        self.configure(menu=menubar)

    # ---------- Tiện ích dùng chung ----------
    def set_status(self, text: str) -> None:
        pm = self.ctx.parking
        free = "  |  ".join(f"{config.VEHICLE_LABELS[vt]}: {pm.free_count(vt)} trống"
                             for vt in config.VEHICLE_TYPES)
        self.var_status.set(f"{text}      [{free}]")

    def refresh_all(self, message: str = "Đã làm mới dữ liệu") -> None:
        for tab in self.tab_widgets:
            tab.refresh()
        self.set_status(message)

    def _warn_expiring(self) -> None:
        expiring = self.ctx.passes.expiring()
        if expiring:
            names = "\n".join(f"- {p.plate} ({p.owner}) còn {p.days_left()} ngày" for p in expiring[:8])
            messagebox.showwarning("Vé tháng sắp hết hạn",
                                   f"Có {len(expiring)} vé tháng sắp hết hạn:\n{names}", parent=self)

    # ---------- Chức năng menu ----------
    def backup_now(self) -> None:
        try:
            n = self.ctx.backup_all()
        except StorageError as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Sao lưu", f"{n} file")
        messagebox.showinfo("Sao lưu", f"Đã sao lưu {n} file vào:\n{self.ctx.slot_storage.backup_dir}", parent=self)

    def restore_backup(self) -> None:
        if not messagebox.askyesno(
                "Khôi phục dữ liệu",
                "Dữ liệu hiện tại sẽ bị thay bằng bản sao lưu gần nhất của từng file.\n"
                "Bạn nên 'Sao lưu dữ liệu ngay' trước. Tiếp tục?", parent=self):
            return
        try:
            n = self.ctx.restore_all()
        except StorageError as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Khôi phục", f"{n} file")
        self.refresh_all()
        messagebox.showinfo("Khôi phục", f"Đã khôi phục {n} file.", parent=self)

    def export_all_csv(self) -> None:
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")],
                                            initialfile=f"tat_ca_luot_gui_{datetime.now():%Y%m%d}.csv")
        if not path:
            return
        try:
            n = export_tickets_csv(self.ctx.parking.tickets, path)
        except StorageError as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xuất CSV", f"{n} dòng")
        messagebox.showinfo("Đã xuất", f"Đã xuất {n} dòng ra:\n{path}", parent=self)

    def export_json(self) -> None:
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".json",
                                            filetypes=[("JSON", "*.json")],
                                            initialfile=f"bao_cao_{datetime.now():%Y%m%d}.json")
        if not path:
            return
        try:
            export_summary_json(self.ctx.parking, self.ctx.passes, path)
        except StorageError as e:
            report_error(e, self)
            return
        messagebox.showinfo("Đã xuất", f"Đã lưu báo cáo:\n{path}", parent=self)

    def change_password(self) -> None:
        ChangePasswordDialog(self, self.ctx.accounts, self.account.username)

    def show_sysinfo(self) -> None:
        messagebox.showinfo("Thông tin hệ thống",
                            f"Python: {sys.version.split()[0]}\nHệ điều hành: {platform.system()} "
                            f"{platform.release()}\nTk: {tk.TkVersion}\nThư mục dữ liệu: {config.DATA_DIR}",
                            parent=self)

    def show_about(self) -> None:
        messagebox.showinfo("Giới thiệu", f"{config.APP_NAME}\nPhiên bản {config.APP_VERSION}\n"
                            "Học phần Lập trình Python - Bộ môn KHDL & TTNT", parent=self)

    def logout(self) -> None:
        if messagebox.askyesno("Đăng xuất", "Bạn có chắc muốn đăng xuất?", parent=self):
            activity_log.log_action(self.account.username, "Đăng xuất")
            self.logged_out = True
            self.destroy()

    def on_exit(self) -> None:
        if messagebox.askyesno("Thoát", "Bạn có chắc muốn thoát ứng dụng?", parent=self):
            activity_log.log_action(self.account.username, "Thoát ứng dụng")
            self.destroy()
