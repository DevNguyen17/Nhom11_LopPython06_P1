"""SlotCanvas: custom widget kế thừa tk.Canvas, vẽ sơ đồ ô đỗ theo khu."""
import math
import tkinter as tk
from typing import Callable, Optional

import config


class SlotCanvas(tk.Canvas):
    CELL_W, CELL_H, GAP, MARGIN, HEADER = 56, 44, 8, 12, 26

    def __init__(self, parent, on_select: Optional[Callable] = None, **kwargs):
        kwargs.setdefault("bg", "white")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(parent, **kwargs)
        self.on_select = on_select
        self.selected: Optional[str] = None
        self._slots = []
        self._bind_events()

    def _bind_events(self) -> None:
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Button-1>", self._on_click)
        self.bind("<MouseWheel>", lambda e: self.yview_scroll(int(-e.delta / 120), "units"))
        self.bind("<Button-4>", lambda _e: self.yview_scroll(-1, "units"))   # Linux
        self.bind("<Button-5>", lambda _e: self.yview_scroll(1, "units"))

    def draw(self, slots: list) -> None:
        self._slots = list(slots)
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        width = max(self.winfo_width(), 240)
        cols = max(1, (width - 2 * self.MARGIN + self.GAP) // (self.CELL_W + self.GAP))
        y = self.MARGIN
        for zone in sorted({s.zone for s in self._slots}):
            zone_slots = sorted((s for s in self._slots if s.zone == zone),
                                key=lambda s: s.slot_id)
            used = sum(1 for s in zone_slots if not s.is_free)
            label = config.VEHICLE_LABELS[zone_slots[0].vehicle_type]
            self.create_text(self.MARGIN, y, anchor="nw", font=config.FONT_BOLD,
                             fill=config.COLOR_PRIMARY,
                             text=f"Khu {zone} - {label}  ({used}/{len(zone_slots)} có xe)")
            y += self.HEADER
            for i, slot in enumerate(zone_slots):
                row, col = divmod(i, cols)
                x0 = self.MARGIN + col * (self.CELL_W + self.GAP)
                y0 = y + row * (self.CELL_H + self.GAP)
                chosen = slot.slot_id == self.selected
                self.create_rectangle(
                    x0, y0, x0 + self.CELL_W, y0 + self.CELL_H,
                    fill=config.COLOR_FREE if slot.is_free else config.COLOR_OCCUPIED,
                    outline=config.COLOR_SELECTED if chosen else "#424242",
                    width=4 if chosen else 1, tags=("slot", slot.slot_id))
                self.create_text(x0 + self.CELL_W / 2, y0 + self.CELL_H / 2,
                                 text=slot.slot_id, fill=config.COLOR_TEXT_LIGHT,
                                 font=config.FONT_BOLD, tags=("slot", slot.slot_id))
            rows = math.ceil(len(zone_slots) / cols)
            y += rows * (self.CELL_H + self.GAP) + self.GAP
        self.configure(scrollregion=(0, 0, width, y))

    def _on_click(self, _event) -> None:
        ids = [t for t in self.gettags("current") if t not in ("slot", "current")]
        if not ids:
            return
        self.selected = ids[0]
        self.redraw()
        if self.on_select:
            self.on_select(self.selected)
