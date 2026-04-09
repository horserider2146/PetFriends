"""Toast notification popup - slides in from bottom right."""

import tkinter as tk
from memory_store import update_reaction

PW = 320
PH = 110


class PopupWindow:
    def __init__(self, parent, display_msg, raw_msg, state):
        self.raw_msg = raw_msg
        self.state   = state

        self.win = tk.Toplevel(parent)
        self.win.overrideredirect(True)
        self.win.wm_attributes("-topmost", True)
        self.win.wm_attributes("-toolwindow", True)
        self.win.configure(bg="#1e1e1e")

        self._sw = parent.winfo_screenwidth()
        self._sh = parent.winfo_screenheight()
        self._tx = self._sw - PW - 15          # target x
        self._ty = self._sh - PH - 55          # target y (above taskbar)

        # Start off-screen below
        self.win.geometry(f"{PW}x{PH}+{self._tx}+{self._sh}")
        self._build_ui(display_msg)
        self._slide_in()

    def _build_ui(self, display_msg):
        # ── header bar ────────────────────────────────────────────────────────
        hdr = tk.Frame(self.win, bg="#2d2d2d", height=26)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(
            hdr, text="🪞 Mirror Bot",
            bg="#2d2d2d", fg="#cccccc",
            font=("Segoe UI", 9, "bold"), padx=8,
        ).pack(side="left", pady=3)

        tk.Button(
            hdr, text="×",
            bg="#2d2d2d", fg="#aaaaaa", bd=0,
            font=("Segoe UI", 12),
            activebackground="#c0392b", activeforeground="white",
            command=self._close,
        ).pack(side="right", padx=4, pady=1)

        # ── message ───────────────────────────────────────────────────────────
        body = tk.Frame(self.win, bg="#1e1e1e")
        body.pack(fill="both", expand=True, padx=10, pady=(6, 2))

        tk.Label(
            body, text=display_msg,
            bg="#1e1e1e", fg="#eeeeee",
            font=("Segoe UI", 10),
            wraplength=296, justify="left", anchor="w",
        ).pack(fill="x")

        # ── reactions ─────────────────────────────────────────────────────────
        btns = tk.Frame(self.win, bg="#1e1e1e")
        btns.pack(fill="x", padx=10, pady=(0, 6))

        for label, emoji in [("  +1  ", "👍"), ("  meh ", "😐"), (" rip  ", "💀")]:
            tk.Button(
                btns, text=label,
                bg="#2d2d2d", fg="#cccccc", bd=0,
                font=("Segoe UI", 9),
                padx=4, pady=3,
                activebackground="#444444", activeforeground="white",
                command=lambda r=emoji: self._react(r),
            ).pack(side="left", padx=(0, 6))

        # progress bar (shrinks to zero over 7 seconds)
        self._progress_frame = tk.Frame(self.win, bg="#3a86ff", height=3)
        self._progress_frame.place(x=0, y=PH - 3, width=PW)
        self._progress_width = PW
        self._tick_progress()

        self._auto_close = self.win.after(7000, self._close)

    # ─────────────────────────────────────────────── animation helpers

    def _tick_progress(self):
        self._progress_width -= PW / (7000 / 50)
        if self._progress_width > 0:
            self._progress_frame.place(x=0, y=PH - 3,
                                        width=max(0, int(self._progress_width)))
            self.win.after(50, self._tick_progress)

    def _slide_in(self):
        cur_y = int(self.win.geometry().split("+")[2])
        if cur_y > self._ty:
            step = max(1, (cur_y - self._ty) // 4)
            next_y = max(self._ty, cur_y - step)
            self.win.geometry(f"{PW}x{PH}+{self._tx}+{next_y}")
            self.win.after(14, self._slide_in)

    # ─────────────────────────────────────────────── actions

    def _react(self, reaction):
        update_reaction(self.raw_msg, reaction)
        self._close()

    def _close(self):
        try:
            self.win.after_cancel(self._auto_close)
        except Exception:
            pass
        self.win.destroy()
