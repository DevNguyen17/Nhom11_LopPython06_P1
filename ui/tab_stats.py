"""Tab 5: Thống kê - tình trạng ô, doanh thu 7 ngày (biểu đồ Canvas), cảnh báo vé tháng."""
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

import config
from services import activity_log
from services.exporter import export_summary_json
from services.storage import StorageError
from ui.base_tab import BaseTab
from ui.widgets import fmt_date, fmt_money, report_error


class BarChart(tk.Canvas):
    """Custom widget: biểu đồ cột vẽ bằng Canvas, tự vẽ lại khi đổi kích thước."""

    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", "white")
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#BDBDBD")
        super().__init__(parent, **kwargs)
        self.data = []          # [(nhãn, giá trị)]
        self.chart_title = ""
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_data(self, data: list, title: str = "") -> None:
        self.data, self.chart_title = data, title
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        w, h = max(self.winfo_width(), 300), max(self.winfo_height(), 180)
        self.create_text(w / 2, 14, text=self.chart_title, font=config.FONT_BOLD, fill=config.COLOR_PRIMARY)
        peak = max((v for _, v in self.data), default=0)
        if not self.data or peak == 0:
            self.create_text(w / 2, h / 2, text="Chưa có doanh thu trong giai đoạn này",
                             fill="#757575", font=config.FONT_MAIN)
            return
        left, right, top, bottom = 60, 20, 34, 34
        plot_w, plot_h = w - left - right, h - top - bottom
        self.create_line(left, top, left, h - bottom, fill="#424242")
        self.create_line(left, h - bottom, w - right, h - bottom, fill="#424242")
        for i in range(5):                              # vạch chia trục Y
            value = peak * i / 4
            y = h - bottom - plot_h * i / 4
            self.create_line(left - 4, y, left, y, fill="#424242")
            self.create_text(left - 6, y, text=f"{int(value / 1000)}k", anchor="e", font=("Segoe UI", 8))
        slot = plot_w / len(self.data)
        for i, (label, value) in enumerate(self.data):
            x0 = left + i * slot + slot * 0.2
            x1 = left + (i + 1) * slot - slot * 0.2
            y1 = h - bottom
            y0 = y1 - plot_h * value / peak
            self.create_rectangle(x0, y0, x1, y1, fill=config.COLOR_PRIMARY, outline="")
            self.create_text((x0 + x1) / 2, y0 - 8, text=f"{value:,}".replace(",", "."), font=("Segoe UI", 8))
            self.create_text((x0 + x1) / 2, y1 + 12, text=label, font=("Segoe UI", 9))


class StatsTab(BaseTab):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        top = ttk.LabelFrame(self, text="Tổng quan", padding=config.PAD)
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.columnconfigure(0, weight=1)
        self.lbl_summary = ttk.Label(top, font=config.FONT_MAIN, justify="left")
        self.lbl_summary.grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Xuất báo cáo JSON", command=self.export_json).grid(row=0, column=1)

        self.chart = BarChart(self, height=260)
        self.chart.grid(row=1, column=0, sticky="nsew", pady=config.PAD, padx=(0, config.PAD))

        side = ttk.LabelFrame(self, text="Vé tháng sắp hết hạn", padding=config.PAD)
        side.grid(row=1, column=1, sticky="nsew", pady=config.PAD)
        side.columnconfigure(0, weight=1)
        side.rowconfigure(0, weight=1)
        self.listbox = tk.Listbox(side, font=config.FONT_MAIN, height=8, activestyle="none")
        sb = ttk.Scrollbar(side, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")

    def refresh(self) -> None:
        pm = self.ctx.parking
        s = pm.summary()
        occ = pm.occupancy()
        lines = [f"Tổng lượt gửi: {s['total_tickets']}   |   Đang trong bãi: {s['in_lot']}   |   "
                 f"Đã ra: {s['closed']}   |   Lượt vé tháng: {s['monthly_tickets']}",
                 f"Tổng doanh thu phí gửi: {fmt_money(s['revenue_total'])}"]
        for vt in config.VEHICLE_TYPES:
            used, total = occ[vt]
            pct = (used * 100 // total) if total else 0       # tránh chia cho 0
            lines.append(f"{config.VEHICLE_LABELS[vt]}: {used}/{total} ô có xe ({pct}%)")
        self.lbl_summary.configure(text="\n".join(lines))
        revenue = pm.revenue_by_day(7)
        self.chart.set_data([(d.strftime("%d/%m"), v) for d, v in revenue.items()],
                            "Doanh thu 7 ngày gần nhất (VNĐ)")
        self.listbox.delete(0, "end")
        expiring = self.ctx.passes.expiring()
        if not expiring:
            self.listbox.insert("end", "(Không có vé nào sắp hết hạn)")
        for p in sorted(expiring, key=lambda p: p.end_date):
            self.listbox.insert("end", f"{p.pass_id} - {p.plate} - {p.owner}: "
                                       f"còn {p.days_left()} ngày (đến {fmt_date(p.end_date)})")

    def export_json(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".json", filetypes=[("JSON", "*.json")],
            initialfile=f"bao_cao_{datetime.now():%Y%m%d_%H%M}.json")
        if not path:
            return
        try:
            export_summary_json(self.ctx.parking, self.ctx.passes, path)
        except StorageError as e:
            report_error(e, self)
            return
        activity_log.log_action(self.account.username, "Xuất báo cáo JSON", path)
        messagebox.showinfo("Đã xuất", f"Đã lưu báo cáo:\n{path}", parent=self)
