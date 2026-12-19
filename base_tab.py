"""Lớp cơ sở cho các tab của MainApp."""
from tkinter import ttk

import config


class BaseTab(ttk.Frame):
    """Mỗi tab giữ tham chiếu tới app (ngữ cảnh, tài khoản) và có hàm refresh()."""

    def __init__(self, parent, app):
        super().__init__(parent, padding=config.PAD)
        self.app = app
        self.ctx = app.ctx
        self.account = app.account

    @property
    def is_admin(self) -> bool:
        return self.account.is_admin

    def refresh(self) -> None:  # các tab con ghi đè
        pass
