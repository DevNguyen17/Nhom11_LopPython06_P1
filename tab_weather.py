"""Tab Thời tiết: lấy dự báo từ API Open-Meteo, hiển thị và gợi ý vận hành bãi xe."""
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import config
from services import activity_log
from services.storage import StorageError
from services.weather_service import WeatherError
from ui.base_tab import BaseTab
from ui.widgets import clear_tree, make_tree


class WeatherTab(BaseTab):
    COLUMNS = [("date", "Ngày", 110, "center"), ("desc", "Thời tiết", 170, "w"),
               ("tmax", "Cao nhất (°C)", 110, "center"), ("tmin", "Thấp nhất (°C)", 110, "center"),
               ("rain", "Lượng mưa (mm)", 120, "center")]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.service = self.ctx.weather
        self._busy = False
        self._queue = queue.Queue()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew")
        bar.columnconfigure(1, weight=1)
        self.btn_update = ttk.Button(bar, text="Cập nhật từ API", style="Primary.TButton",
                                     command=self.start_update)
        self.btn_update.grid(row=0, column=0, padx=(0, config.PAD))
        self.lbl_status = ttk.Label(bar, style="Hint.TLabel")
        self.lbl_status.grid(row=0, column=1, sticky="w")

        ttk.Label(self, style="Hint.TLabel", text=f"Địa điểm: {config.WEATHER_PLACE}  |  "
                  f"Nguồn: {config.WEATHER_SOURCE}  |  Giấy phép: {config.WEATHER_LICENSE}"
                  ).grid(row=1, column=0, sticky="w", pady=(2, config.PAD))

        frame, self.tree = make_tree(self, self.COLUMNS, height=8)
        frame.grid(row=2, column=0, sticky="nsew")
        self.tree.tag_configure("rain", background="#E3F2FD")
        self.tree.tag_configure("hot", background="#FFF3E0")

        tips = ttk.LabelFrame(self, text="Gợi ý vận hành bãi xe", padding=config.PAD)
        tips.grid(row=3, column=0, sticky="ew", pady=(config.PAD, 0))
        tips.columnconfigure(0, weight=1)
        self.listbox = tk.Listbox(tips, height=5, font=config.FONT_MAIN, activestyle="none")
        self.listbox.grid(row=0, column=0, sticky="ew")

    # ---------- Hiển thị ----------
    def refresh(self) -> None:
        try:
            days, fetched = self.service.load_cached()
        except StorageError as e:
            days, fetched = [], None
            self.lbl_status.configure(text=str(e))
        else:
            self.lbl_status.configure(
                text=f"Cập nhật lần cuối: {fetched}" if fetched
                else "Chưa có dữ liệu. Bấm 'Cập nhật từ API' (cần Internet).")
        self._show(days)

    def _show(self, days: list) -> None:
        clear_tree(self.tree)
        for d in days:
            tag = ("rain",) if d.is_rainy else (("hot",) if d.is_hot else ())
            self.tree.insert("", "end", iid=d.day.isoformat(), tags=tag, values=(
                d.day.strftime("%d/%m/%Y"), d.description, f"{d.temp_max:.1f}",
                "-" if d.temp_min is None else f"{d.temp_min:.1f}", f"{d.rain_mm:.1f}"))
        self.listbox.delete(0, "end")
        if days:
            for tip in self.service.advice(days):
                self.listbox.insert("end", tip)

    # ---------- Gọi API ở luồng nền (giao diện không bị đứng) ----------
    def start_update(self) -> None:
        if self._busy:
            return
        self._busy = True
        self.btn_update.configure(state="disabled")
        self.lbl_status.configure(text="Đang tải dữ liệu từ Open-Meteo...")
        threading.Thread(target=self._worker, daemon=True).start()
        self.after(150, self._poll)

    def _worker(self) -> None:
        try:
            self._queue.put(("ok", self.service.fetch_and_save()))
        except (WeatherError, StorageError) as e:      # lỗi đã được viết thân thiện
            self._queue.put(("error", e))

    def _poll(self) -> None:
        try:
            kind, payload = self._queue.get_nowait()
        except queue.Empty:
            self.after(150, self._poll)
            return
        self._busy = False
        self.btn_update.configure(state="normal")
        if kind == "ok":
            days, fetched, skipped = payload
            self._show(days)
            note = f" (bỏ {skipped} ngày dữ liệu lỗi)" if skipped else ""
            self.lbl_status.configure(text=f"Cập nhật lần cuối: {fetched}{note}")
            activity_log.log_action(self.account.username, "Cập nhật thời tiết", f"{len(days)} ngày")
            self.app.set_status(f"Đã cập nhật thời tiết {len(days)} ngày từ Open-Meteo")
        else:
            self.refresh()                              # quay về dữ liệu đã lưu (nếu có)
            messagebox.showwarning("Không lấy được thời tiết",
                                   f"{payload}\n\nỨng dụng vẫn dùng dữ liệu đã lưu lần trước (nếu có).",
                                   parent=self)
