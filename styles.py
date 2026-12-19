"""Thiết lập giao diện thống nhất: font, màu, khoảng cách."""
from tkinter import ttk

import config


def apply_style(root) -> None:
    root.configure(bg=config.COLOR_BG)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:  # noqa: BLE001 - theme không có thì dùng mặc định của hệ điều hành
        pass
    bg = config.COLOR_BG
    for name in ("TFrame", "TLabel", "TLabelframe", "TCheckbutton", "TRadiobutton"):
        style.configure(name, background=bg, font=config.FONT_MAIN)
    style.configure("TLabelframe.Label", background=bg, font=config.FONT_BOLD,
                    foreground=config.COLOR_PRIMARY)
    style.configure("TButton", font=config.FONT_MAIN, padding=(10, 4))
    style.configure("Primary.TButton", font=config.FONT_BOLD, padding=(12, 6),
                    background=config.COLOR_PRIMARY, foreground="white")
    style.map("Primary.TButton", background=[("active", "#0D47A1"), ("disabled", "#9E9E9E")])
    style.configure("Title.TLabel", font=config.FONT_TITLE, foreground=config.COLOR_PRIMARY)
    style.configure("Hint.TLabel", foreground="#616161")
    style.configure("Treeview", font=config.FONT_MAIN, rowheight=24)
    style.configure("Treeview.Heading", font=config.FONT_BOLD)
    style.configure("TNotebook.Tab", font=config.FONT_BOLD, padding=(14, 6))
    style.configure("TEntry", padding=3)
