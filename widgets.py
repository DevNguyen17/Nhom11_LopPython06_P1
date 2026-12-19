"""Widget dùng chung: DatePicker (custom widget), Treeview có sắp xếp, hàm định dạng."""
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk
from typing import Optional

import config
from services.storage import StorageError

LABEL_TO_TYPE = {label: vt for vt, label in config.VEHICLE_LABELS.items()}
TYPE_LABELS = list(config.VEHICLE_LABELS.values())
ROLE_TO_KEY = {label: key for key, label in config.ROLE_LABELS.items()}


def fmt_money(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + " đ"


def fmt_dt(value: Optional[datetime]) -> str:
    return value.strftime("%d/%m/%Y %H:%M") if value else ""


def fmt_date(value: Optional[date]) -> str:
    return value.strftime("%d/%m/%Y") if value else ""


def report_error(exc: Exception, parent=None) -> None:
    """Hiển thị lỗi thân thiện: lỗi dữ liệu nhập -> cảnh báo; lỗi file -> báo lỗi."""
    if isinstance(exc, StorageError):
        messagebox.showerror("Lỗi dữ liệu", str(exc), parent=parent)
    else:
        messagebox.showwarning("Chưa thể thực hiện", str(exc), parent=parent)


class DatePicker(ttk.Frame):
    """Custom widget kế thừa ttk.Frame: chọn ngày bằng ba Combobox (ngày/tháng/năm)."""

    def __init__(self, parent, allow_empty: bool = False, initial: Optional[date] = None):
        super().__init__(parent)
        self.allow_empty = allow_empty
        self.var_day, self.var_month, self.var_year = (tk.StringVar() for _ in range(3))
        blank = [""] if allow_empty else []
        this_year = date.today().year
        self.cb_day = ttk.Combobox(self, textvariable=self.var_day, state="readonly",
                                   width=4, values=blank + [f"{d:02d}" for d in range(1, 32)])
        self.cb_month = ttk.Combobox(self, textvariable=self.var_month, state="readonly",
                                     width=4, values=blank + [f"{m:02d}" for m in range(1, 13)])
        self.cb_year = ttk.Combobox(self, textvariable=self.var_year, state="readonly",
                                    width=6, values=blank + [str(y) for y in
                                                             range(this_year - 3, this_year + 4)])
        for col, cb in enumerate((self.cb_day, self.cb_month, self.cb_year)):
            cb.grid(row=0, column=col, padx=(0, 3))
        self.set(initial)

    def set(self, value: Optional[date]) -> None:
        if value is None:
            if self.allow_empty:
                self.var_day.set(""), self.var_month.set(""), self.var_year.set("")
                return
            value = date.today()
        year = str(value.year)
        if year not in self.cb_year["values"]:
            self.cb_year["values"] = tuple(self.cb_year["values"]) + (year,)
        self.var_day.set(f"{value.day:02d}")
        self.var_month.set(f"{value.month:02d}")
        self.var_year.set(year)

    def get(self) -> str:
        """Trả về 'YYYY-MM-DD', hoặc '' nếu cho phép trống và chưa chọn gì."""
        parts = (self.var_year.get(), self.var_month.get(), self.var_day.get())
        if self.allow_empty and not any(parts):
            return ""
        if not all(parts):
            raise ValueError("Vui lòng chọn đủ ngày, tháng và năm")
        try:
            return date(int(parts[0]), int(parts[1]), int(parts[2])).isoformat()
        except ValueError:
            raise ValueError(f"Ngày {parts[2]}/{parts[1]}/{parts[0]} không tồn tại") from None

    def set_state(self, state: str) -> None:
        for cb in (self.cb_day, self.cb_month, self.cb_year):
            cb.configure(state=state)


def _sort_key(text: str):
    """Số -> ngày giờ -> chuỗi, để sắp xếp đúng theo ý nghĩa của cột."""
    plain = text.replace(".", "").replace(" đ", "").replace(",", "").strip()
    try:
        return (0, float(plain))
    except ValueError:
        pass
    for fmt in ("%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return (1, datetime.strptime(text, fmt).timestamp())
        except ValueError:
            continue
    return (2, text.lower())


def sort_tree(tree: ttk.Treeview, col: str, reverse: bool) -> None:
    rows = [(tree.set(k, col), k) for k in tree.get_children("")]
    rows.sort(key=lambda r: _sort_key(r[0]), reverse=reverse)
    for index, (_, k) in enumerate(rows):
        tree.move(k, "", index)
    tree.heading(col, command=lambda: sort_tree(tree, col, not reverse))


def make_tree(parent, columns: list, height: int = 12) -> tuple:
    """Tạo Treeview + thanh cuộn (dùng grid). columns: [(id, tiêu đề, độ rộng, căn lề)]."""
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings",
                        height=height, selectmode="browse")
    ysb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    xsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
    tree.grid(row=0, column=0, sticky="nsew")
    ysb.grid(row=0, column=1, sticky="ns")
    xsb.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    for cid, text, width, anchor in columns:
        tree.heading(cid, text=text, command=lambda c=cid: sort_tree(tree, c, False))
        tree.column(cid, width=width, anchor=anchor, stretch=True)
    tree.tag_configure("open", background="#E8F5E9")
    tree.tag_configure("monthly", background="#E3F2FD")
    tree.tag_configure("expiring", background="#FFF3E0")
    tree.tag_configure("expired", background="#EEEEEE", foreground="#757575")
    return frame, tree


def selected_id(tree: ttk.Treeview) -> Optional[str]:
    """Trả về iid dòng đang chọn (iid được đặt bằng mã bản ghi) hoặc None."""
    sel = tree.selection()
    return sel[0] if sel else None


def clear_tree(tree: ttk.Treeview) -> None:
    tree.delete(*tree.get_children())
