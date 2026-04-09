"""Persistent cat avatar - always-on-top, draggable."""

import tkinter as tk
import random
from compliments import get_compliment
from context_listener import get_context
from memory_store import log_interaction, update_reaction, get_setting, set_setting

# The color used as the transparent "chroma key" on Windows.
# Must not appear in any drawn element.
TRANSPARENT = "#000001"

# Total canvas size. Top portion is the speech bubble (hidden when empty),
# bottom portion is always-visible cat.
W = 300
H = 290

# Cat centre position within the canvas (bottom portion)
CAT_CX = 150
CAT_TOP = 155   # y of top of cat head

# Mood → cat body colour
_MOOD_COLOR = {
    "cheerful":    "#F4A460",
    "judgy":       "#ADADAD",
    "sleepy":      "#B8C8E8",
    "existential": "#C8A8E8",
}
_CAT_DARK  = "#5a3e1b"
_CAT_INNER = "#FFB6C1"
_CAT_NOSE  = "#FF9999"
_EYE_DARK  = "#1a0a00"


class AvatarWindow:
    def __init__(self, state):
        self.state = state
        self._bubble_visible = False
        self._current_msg = None

        self._drag_start_x = 0
        self._drag_start_y = 0
        self._dragging = False

        self.root = tk.Tk()
        if not state.get("cat_visible", True):
            self.root.withdraw()   # hide BEFORE overrideredirect / geometry
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", TRANSPARENT)
        self.root.wm_attributes("-toolwindow", True)  # hide from taskbar
        self.root.configure(bg=TRANSPARENT)

        # Load saved position or default to bottom-right
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        saved_x = get_setting("cat_x")
        saved_y = get_setting("cat_y")
        x = int(saved_x) if saved_x is not None else sw - W - 12
        y = int(saved_y) if saved_y is not None else sh - H - 52
        self.root.geometry(f"{W}x{H}+{x}+{y}")

        self.canvas = tk.Canvas(
            self.root, width=W, height=H,
            bg=TRANSPARENT, highlightthickness=0,
        )
        self.canvas.pack()

        self._dog = None          # set later via set_dog()
        self._home_x = x
        self._home_y = y
        self._invading = False

        self._draw_cat()
        self._schedule_blink()
        self._schedule_breathe()

    # ------------------------------------------------------------------ drawing

    def _cat_color(self):
        return _MOOD_COLOR.get(self.state["mood_engine"].get_mood(), "#F4A460")

    def _draw_cat(self, blinking=False):
        self.canvas.delete("cat")
        c   = self.canvas
        cx  = CAT_CX
        ty  = CAT_TOP
        col = self._cat_color()

        # ── body ──────────────────────────────────────────────────────────────
        c.create_oval(cx-36, ty+58, cx+36, ty+118,
                      fill=col, outline=_CAT_DARK, width=1.5, tags="cat")

        # ── head ──────────────────────────────────────────────────────────────
        c.create_oval(cx-42, ty, cx+42, ty+72,
                      fill=col, outline=_CAT_DARK, width=1.5, tags="cat")

        # ── ears ──────────────────────────────────────────────────────────────
        c.create_polygon(cx-40, ty+22, cx-24, ty-14, cx-6, ty+14,
                          fill=col, outline=_CAT_DARK, width=1.5, tags="cat")
        c.create_polygon(cx-36, ty+18, cx-24, ty-3, cx-10, ty+13,
                          fill=_CAT_INNER, outline="", tags="cat")

        c.create_polygon(cx+6, ty+14, cx+24, ty-14, cx+40, ty+22,
                          fill=col, outline=_CAT_DARK, width=1.5, tags="cat")
        c.create_polygon(cx+10, ty+13, cx+24, ty-3, cx+36, ty+18,
                          fill=_CAT_INNER, outline="", tags="cat")

        # ── tail (arc curling left) ────────────────────────────────────────────
        c.create_arc(cx-90, ty+65, cx-18, ty+130,
                     start=270, extent=165,
                     style="arc", outline=col, width=9, tags="cat")
        c.create_arc(cx-90, ty+65, cx-18, ty+130,
                     start=270, extent=165,
                     style="arc", outline=_CAT_DARK, width=1.5, tags="cat")

        # ── eyes ──────────────────────────────────────────────────────────────
        mood = self.state["mood_engine"].get_mood()
        if blinking or mood == "sleepy":
            # closed / sleepy arcs
            c.create_arc(cx-32, ty+22, cx-10, ty+42, start=0, extent=180,
                          fill=_EYE_DARK, outline="", tags="cat")
            c.create_arc(cx+10, ty+22, cx+32, ty+42, start=0, extent=180,
                          fill=_EYE_DARK, outline="", tags="cat")
        else:
            # whites
            c.create_oval(cx-32, ty+20, cx-10, ty+44,
                           fill="white", outline=_CAT_DARK, width=1, tags="cat")
            c.create_oval(cx+10, ty+20, cx+32, ty+44,
                           fill="white", outline=_CAT_DARK, width=1, tags="cat")
            # pupils (narrower when judgy)
            pw = 7 if mood == "judgy" else 11
            c.create_oval(cx-22, ty+24, cx-22+pw*2, ty+40,
                           fill=_EYE_DARK, outline="", tags="cat")
            c.create_oval(cx+22-pw*2, ty+24, cx+22, ty+40,
                           fill=_EYE_DARK, outline="", tags="cat")
            # shine
            c.create_oval(cx-24, ty+25, cx-20, ty+29,
                           fill="white", outline="", tags="cat")
            c.create_oval(cx+20, ty+25, cx+24, ty+29,
                           fill="white", outline="", tags="cat")

        # ── nose ──────────────────────────────────────────────────────────────
        c.create_polygon(cx-3, ty+50, cx+3, ty+50, cx, ty+55,
                          fill=_CAT_NOSE, outline="", tags="cat")

        # ── mouth ─────────────────────────────────────────────────────────────
        c.create_line(cx, ty+55, cx-7, ty+61, fill=_CAT_DARK, width=1.5, tags="cat")
        c.create_line(cx, ty+55, cx+7, ty+61, fill=_CAT_DARK, width=1.5, tags="cat")

        # ── whiskers ──────────────────────────────────────────────────────────
        c.create_line(cx-44, ty+46, cx-8, ty+50, fill=_CAT_DARK, width=1, tags="cat")
        c.create_line(cx-46, ty+53, cx-8, ty+53, fill=_CAT_DARK, width=1, tags="cat")
        c.create_line(cx+8, ty+50, cx+44, ty+46, fill=_CAT_DARK, width=1, tags="cat")
        c.create_line(cx+8, ty+53, cx+46, ty+53, fill=_CAT_DARK, width=1, tags="cat")

        # ── mood label ────────────────────────────────────────────────────────
        mood_label = {
            "cheerful": "( ^ ω ^ )",
            "judgy": "( ¬ ¬ )",
            "sleepy": "( - _ - ) zzz",
            "existential": "( ° ʖ ° )",
        }.get(mood, "( ^ ω ^ )")
        c.create_text(cx, ty + 130, text=mood_label,
                       font=("Segoe UI", 8), fill="#888888", tags="cat")

        # bind click and drag to cat shapes
        self.canvas.tag_bind("cat", "<Button-1>",        self._on_press)
        self.canvas.tag_bind("cat", "<B1-Motion>",       self._on_drag)
        self.canvas.tag_bind("cat", "<ButtonRelease-1>", self._on_release)

    # ─────────────────────────────────────────────── animations

    def _schedule_blink(self):
        self.root.after(random.randint(3000, 7000), self._blink)

    def _blink(self):
        self._draw_cat(blinking=True)
        self.root.after(140, lambda: self._draw_cat(blinking=False))
        self._schedule_blink()

    def _schedule_breathe(self):
        self.root.after(2200, self._breathe)

    def _breathe(self):
        """Subtle scale pulse on the cat."""
        self.canvas.scale("cat", CAT_CX, CAT_TOP + 60, 1.018, 1.018)
        self.root.after(450, self._breathe_back)

    def _breathe_back(self):
        self.canvas.scale("cat", CAT_CX, CAT_TOP + 60, 1 / 1.018, 1 / 1.018)
        self._schedule_breathe()

    # ─────────────────────────────────────────────── click / bubble

    def _on_press(self, event):
        self._drag_start_x = event.x_root - self.root.winfo_x()
        self._drag_start_y = event.y_root - self.root.winfo_y()
        self._dragging = False

    def _on_drag(self, event):
        dx = abs(event.x_root - self.root.winfo_x() - self._drag_start_x)
        dy = abs(event.y_root - self.root.winfo_y() - self._drag_start_y)
        if dx > 4 or dy > 4:
            self._dragging = True
        if self._dragging:
            new_x = event.x_root - self._drag_start_x
            new_y = event.y_root - self._drag_start_y
            self.root.geometry(f"+{new_x}+{new_y}")

    def _on_release(self, event):
        if self._dragging:
            # Save position so it persists after restart
            set_setting("cat_x", self.root.winfo_x())
            set_setting("cat_y", self.root.winfo_y())
            self._dragging = False
        else:
            self._on_click(event)

    def _on_click(self, event):
        if self._bubble_visible:
            self._hide_bubble()
        else:
            self._show_compliment()

    def _show_compliment(self):
        context = get_context()
        mode = self.state["mood_engine"].get_mode_for_mood()
        prefix = self.state["mood_engine"].get_prefix()
        msg = get_compliment(mode, context)
        self._current_msg = msg
        log_interaction(msg, mode, context)
        self._draw_bubble(f"{prefix} {msg}")

    def _draw_bubble(self, text):
        self.canvas.delete("bubble")

        bx1, by1 = 6, 5
        bx2, by2 = W - 6, CAT_TOP - 8

        # shadow
        self.canvas.create_rectangle(
            bx1 + 3, by1 + 3, bx2 + 3, by2 + 3,
            fill="#AAAAAA", outline="", tags="bubble",
        )
        # bubble body
        self.canvas.create_rectangle(
            bx1, by1, bx2, by2,
            fill="#FEFEFE", outline="#555555", width=1.5, tags="bubble",
        )
        # pointer triangle
        px = CAT_CX
        self.canvas.create_polygon(
            px - 13, by2,
            px, by2 + 13,
            px + 13, by2,
            fill="#FEFEFE", outline="#555555", width=1.5, tags="bubble",
        )

        # message text
        self.canvas.create_text(
            bx1 + 14, by1 + 12,
            text=text,
            anchor="nw",
            width=bx2 - bx1 - 28,
            font=("Segoe UI", 10),
            fill="#222222",
            tags="bubble",
        )

        # reaction row
        ry = by2 - 24
        for i, (label, key) in enumerate([("(+1)", "👍"), ("(..)", "😐"), ("(rip)", "💀")]):
            rx = bx1 + 26 + i * 72
            rtag = f"react_{i}"
            self.canvas.create_text(
                rx, ry,
                text=label,
                font=("Segoe UI", 9, "bold"),
                fill="#555555",
                tags=("bubble", rtag),
                activefill="#111111",
            )
            self.canvas.tag_bind(rtag, "<Button-1>",
                                  lambda e, r=key: self._react(r))

        # dismiss on click anywhere on bubble background
        self.canvas.tag_bind("bubble", "<Button-1>", self._on_bubble_click)

        self._bubble_visible = True
        self._auto_hide = self.root.after(8000, self._hide_bubble)

    def _on_bubble_click(self, event):
        # Only dismiss if not clicking a reaction tag
        self._hide_bubble()

    def _hide_bubble(self):
        try:
            self.root.after_cancel(self._auto_hide)
        except Exception:
            pass
        self.canvas.delete("bubble")
        self._bubble_visible = False

    def _react(self, reaction):
        if self._current_msg:
            update_reaction(self._current_msg, reaction)
        self._hide_bubble()

    # ─────────────────────────────────────────────── toast (from scheduler)

    def show_toast(self, display_msg, raw_msg):
        from popup_window import PopupWindow
        self._current_msg = raw_msg
        PopupWindow(self.root, display_msg, raw_msg, self.state)

    # ─────────────────────────────────────────────── dog invasion

    def set_dog(self, dog_window):
        """Call after both windows exist to wire up the invasion mechanic."""
        self._dog = dog_window
        self._home_x = self.root.winfo_x()
        self._home_y = self.root.winfo_y()
        dog_window.set_click_callback(self.go_to_dog_now)

    def go_to_dog_now(self):
        """Dog was clicked — cat immediately heads over."""
        if self._dog is None or self._invading:
            return
        self._invading = True
        self._home_x = self.root.winfo_x()
        self._home_y = self.root.winfo_y()
        dog_cx, dog_cy = self._dog.get_center()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        raw_x = dog_cx - W // 2 + 30
        raw_y = dog_cy - H // 2
        self._target_x = max(0, min(raw_x, sw - W))
        self._target_y = max(0, min(raw_y, sh - H))
        self._invasion_steps = 0
        # Scale step limit to actual travel distance so cat always arrives
        dist_to_target = ((self._target_x - self._home_x) ** 2
                          + (self._target_y - self._home_y) ** 2) ** 0.5
        self._max_invasion_steps = max(120, int(dist_to_target / 8) + 20)
        self._move_toward_dog()

    def _move_toward_dog(self):
        cx = self.root.winfo_x()
        cy = self.root.winfo_y()
        tx, ty = self._target_x, self._target_y
        dx, dy = tx - cx, ty - cy
        dist = (dx**2 + dy**2) ** 0.5

        if dist < 6 or self._invasion_steps > self._max_invasion_steps:
            # Arrived — poke the dog
            self._dog.react_to_invasion(True)
            # Linger for 4 s then retreat
            self.root.after(4000, self._start_retreat)
            return

        step = min(10, dist)
        nx = round(cx + dx / dist * step)
        ny = round(cy + dy / dist * step)
        self.root.geometry(f"+{nx}+{ny}")
        self._invasion_steps += 1
        self.root.after(22, self._move_toward_dog)

    def _start_retreat(self):
        self._dog.react_to_invasion(False)
        self._retreat_steps = 0
        cx = self.root.winfo_x()
        cy = self.root.winfo_y()
        dist_home = ((self._home_x - cx) ** 2 + (self._home_y - cy) ** 2) ** 0.5
        self._max_retreat_steps = max(120, int(dist_home / 8) + 20)
        self._move_home()

    def _move_home(self):
        cx = self.root.winfo_x()
        cy = self.root.winfo_y()
        hx, hy = self._home_x, self._home_y
        dx, dy = hx - cx, hy - cy
        dist = (dx**2 + dy**2) ** 0.5

        if dist < 6 or self._retreat_steps > self._max_retreat_steps:
            self.root.geometry(f"+{hx}+{hy}")
            set_setting("cat_x", hx)
            set_setting("cat_y", hy)
            self._invading = False
            return

        step = min(10, dist)
        nx = round(cx + dx / dist * step)
        ny = round(cy + dy / dist * step)
        self.root.geometry(f"+{nx}+{ny}")
        self._retreat_steps += 1
        self.root.after(22, self._move_home)

    # ─────────────────────────────────────────────── run

    def run(self):
        self.root.mainloop()
