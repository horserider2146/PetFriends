"""Dog companion — always-on-top, draggable. Gets disturbed by the cat."""

import tkinter as tk
import random

from memory_store import get_setting, set_setting

TRANSPARENT = "#000001"

DW = 220   # window width
DH = 230   # window height

DOG_CX  = 110
DOG_TOP = 95   # y of top of dog head

_DOG_GOLD  = "#D4A017"
_DOG_DARK  = "#8B6914"
_DOG_SNOUT = "#F0C860"
_DOG_EAR   = "#A07810"
_DOG_NOSE  = "#222222"
_EYE_DARK  = "#1a0a00"

_ANNOYED_MSGS = [
    "PERSONAL SPACE!!",
    "excuse me?!",
    "do you MIND",
    "I was napping...",
    "NOT AGAIN",
    "...really?",
    "stop iiiit!!",
    "go away!!",
]

_RELIEF_MSGS = [
    "finally...",
    "peace at last",
    "*happy tail wag*",
    "( ᵕ•ᴗ•ᵕ )",
    "ahh, quiet",
]


class DogWindow:
    def __init__(self, root, visible=True):
        """root is the Tk() instance owned by AvatarWindow."""
        self.root = root
        self._annoyed = False
        self._bubble_visible = False
        self._auto_hide = None
        self._tail_phase = 0
        self._drag_x = 0
        self._drag_y = 0
        self._dragging = False

        self.win = tk.Toplevel(root)
        if not visible:
            self.win.withdraw()   # hide BEFORE overrideredirect / geometry
        self.win.overrideredirect(True)
        self.win.wm_attributes("-topmost", True)
        self.win.wm_attributes("-transparentcolor", TRANSPARENT)
        self.win.wm_attributes("-toolwindow", True)
        self.win.configure(bg=TRANSPARENT)

        # Load saved position or compute default
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        saved_x = get_setting("dog_x")
        saved_y = get_setting("dog_y")
        x = int(saved_x) if saved_x is not None else max(0, sw - DW - 12 - 330)
        y = int(saved_y) if saved_y is not None else sh - DH - 52
        self.win.geometry(f"{DW}x{DH}+{x}+{y}")
        # home_x/y updated when user drags the dog
        self.home_x = x
        self.home_y = y

        self._click_callback = None   # set via set_click_callback()

        self.canvas = tk.Canvas(
            self.win, width=DW, height=DH,
            bg=TRANSPARENT, highlightthickness=0,
        )
        self.canvas.pack()

        # Canvas-level bindings so drag works even when items are redrawn
        self.canvas.bind("<Button-1>",        self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

        self._draw_dog()
        self._schedule_tail_wag()

    # ---------------------------------------------------------------- drawing

    def _draw_dog(self, blinking=False):
        self.canvas.delete("dog")
        c   = self.canvas
        cx  = DOG_CX
        ty  = DOG_TOP
        col = _DOG_GOLD

        # ── body ──────────────────────────────────────────────────────────────
        c.create_oval(cx-30, ty+58, cx+30, ty+108,
                      fill=col, outline=_DOG_DARK, width=1.5, tags="dog")

        # ── tail (stubby, wags side to side) ──────────────────────────────────
        wag = 14 * (1 if self._tail_phase % 2 == 0 else -1)
        tx, ty2 = cx + 30 + wag, ty + 82
        c.create_line(cx + 28, ty + 82, tx, ty2,
                      fill=col, width=9, tags="dog")
        c.create_line(cx + 28, ty + 82, tx, ty2,
                      fill=_DOG_DARK, width=1.5, tags="dog")
        c.create_oval(tx-7, ty2-7, tx+7, ty2+7,
                      fill=col, outline=_DOG_DARK, width=1.5, tags="dog")

        # ── head ──────────────────────────────────────────────────────────────
        c.create_oval(cx-36, ty, cx+36, ty+62,
                      fill=col, outline=_DOG_DARK, width=1.5, tags="dog")

        # ── floppy ears ───────────────────────────────────────────────────────
        c.create_oval(cx-56, ty+5, cx-20, ty+52,
                      fill=_DOG_EAR, outline=_DOG_DARK, width=1.5, tags="dog")
        c.create_oval(cx+20, ty+5, cx+56, ty+52,
                      fill=_DOG_EAR, outline=_DOG_DARK, width=1.5, tags="dog")

        # ── snout / muzzle ────────────────────────────────────────────────────
        c.create_oval(cx-18, ty+36, cx+18, ty+62,
                      fill=_DOG_SNOUT, outline=_DOG_DARK, width=1, tags="dog")

        # ── nose ──────────────────────────────────────────────────────────────
        c.create_oval(cx-8, ty+36, cx+8, ty+47,
                      fill=_DOG_NOSE, outline="", tags="dog")
        c.create_oval(cx-5, ty+38, cx-2, ty+41,
                      fill="white", outline="", tags="dog")  # shine

        # ── mouth ─────────────────────────────────────────────────────────────
        if self._annoyed:
            c.create_arc(cx-9, ty+53, cx+9, ty+62,
                         start=0, extent=-180,
                         style="arc", outline=_DOG_DARK, width=1.5, tags="dog")
        else:
            c.create_arc(cx-9, ty+50, cx+9, ty+60,
                         start=180, extent=-180,
                         style="arc", outline=_DOG_DARK, width=1.5, tags="dog")

        # ── eyes ──────────────────────────────────────────────────────────────
        if blinking:
            c.create_arc(cx-26, ty+18, cx-8,  ty+34, start=0, extent=180,
                         fill=_EYE_DARK, outline="", tags="dog")
            c.create_arc(cx+8,  ty+18, cx+26, ty+34, start=0, extent=180,
                         fill=_EYE_DARK, outline="", tags="dog")
        else:
            # whites
            c.create_oval(cx-26, ty+16, cx-8,  ty+34,
                          fill="white", outline=_DOG_DARK, width=1, tags="dog")
            c.create_oval(cx+8,  ty+16, cx+26, ty+34,
                          fill="white", outline=_DOG_DARK, width=1, tags="dog")
            # pupils
            c.create_oval(cx-21, ty+20, cx-13, ty+30,
                          fill=_EYE_DARK, outline="", tags="dog")
            c.create_oval(cx+13, ty+20, cx+21, ty+30,
                          fill=_EYE_DARK, outline="", tags="dog")
            # shine
            c.create_oval(cx-22, ty+21, cx-18, ty+25,
                          fill="white", outline="", tags="dog")
            c.create_oval(cx+18, ty+21, cx+22, ty+25,
                          fill="white", outline="", tags="dog")
            if self._annoyed:
                # angry V-brows
                c.create_line(cx-28, ty+12, cx-6, ty+17,
                               fill=_DOG_DARK, width=2.5, tags="dog")
                c.create_line(cx+6,  ty+17, cx+28, ty+12,
                               fill=_DOG_DARK, width=2.5, tags="dog")

        # ── mood label ────────────────────────────────────────────────────────
        label = "( ¬ _ ¬ )" if self._annoyed else "( ᵕ•ᴗ•ᵕ )"
        c.create_text(cx, ty + 118, text=label,
                      font=("Segoe UI", 8), fill="#888888", tags="dog")


    # ---------------------------------------------------------------- tail wag

    def _schedule_tail_wag(self):
        self.root.after(380, self._wag)

    def _wag(self):
        if not self._annoyed and not self._dragging:
            self._tail_phase += 1
            self._draw_dog()
        self._schedule_tail_wag()

    # ---------------------------------------------------------------- reactions

    def react_to_invasion(self, nearby: bool):
        """Cat calls this when it arrives / retreats."""
        was_annoyed = self._annoyed
        self._annoyed = nearby
        self._draw_dog()

        if nearby and not was_annoyed:
            self._show_bubble(random.choice(_ANNOYED_MSGS))
        elif not nearby and was_annoyed:
            self._cancel_auto_hide()
            self.canvas.delete("dog_bubble")
            self._bubble_visible = False
            self.root.after(600, self._show_relief)

    def _show_relief(self):
        self._show_bubble(random.choice(_RELIEF_MSGS))
        self._auto_hide = self.root.after(3500, self._hide_bubble)

    def _show_bubble(self, text):
        self._cancel_auto_hide()
        self.canvas.delete("dog_bubble")

        bx1, by1 = 4, 4
        bx2, by2 = DW - 4, DOG_TOP - 6

        self.canvas.create_rectangle(
            bx1+3, by1+3, bx2+3, by2+3,
            fill="#AAAAAA", outline="", tags="dog_bubble",
        )
        self.canvas.create_rectangle(
            bx1, by1, bx2, by2,
            fill="#FEFEFE", outline="#555555", width=1.5, tags="dog_bubble",
        )
        px = DOG_CX
        self.canvas.create_polygon(
            px-12, by2, px, by2+12, px+12, by2,
            fill="#FEFEFE", outline="#555555", width=1.5, tags="dog_bubble",
        )
        self.canvas.create_text(
            bx1+12, by1+10,
            text=text,
            anchor="nw",
            width=bx2 - bx1 - 24,
            font=("Segoe UI", 10, "bold"),
            fill="#222222",
            tags="dog_bubble",
        )
        self._bubble_visible = True

    def _cancel_auto_hide(self):
        if self._auto_hide is not None:
            try:
                self.root.after_cancel(self._auto_hide)
            except Exception:
                pass
            self._auto_hide = None

    def _hide_bubble(self):
        self._cancel_auto_hide()
        self.canvas.delete("dog_bubble")
        self._bubble_visible = False

    def set_click_callback(self, fn):
        """fn() is called when the dog is clicked (not dragged)."""
        self._click_callback = fn

    def get_center(self):
        """Return screen coords of dog window centre."""
        x = self.win.winfo_x()
        y = self.win.winfo_y()
        return x + DW // 2, y + DH // 2

    # ---------------------------------------------------------------- drag

    def _on_press(self, event):
        self._drag_x = event.x_root - self.win.winfo_x()
        self._drag_y = event.y_root - self.win.winfo_y()
        self._dragging = False

    def _on_drag(self, event):
        dx = abs(event.x_root - self.win.winfo_x() - self._drag_x)
        dy = abs(event.y_root - self.win.winfo_y() - self._drag_y)
        if dx > 4 or dy > 4:
            self._dragging = True
        if self._dragging:
            nx = event.x_root - self._drag_x
            ny = event.y_root - self._drag_y
            self.win.geometry(f"+{nx}+{ny}")
            self.home_x = nx
            self.home_y = ny

    def _on_release(self, event):
        was_dragging = self._dragging
        self._dragging = False
        if was_dragging:
            set_setting("dog_x", self.win.winfo_x())
            set_setting("dog_y", self.win.winfo_y())
        elif self._click_callback:
            self._click_callback()
