"""Parrot companion — draggable (50% scale), click to open/close notes panel."""

import tkinter as tk
from tkinter import scrolledtext
import json
import os
import random
import time
import uuid

from memory_store import get_setting, set_setting

TRANSPARENT = "#000001"

# 50 % of original 170×220
PW = 85
PH = 110

PAR_CX  = 42   # horizontal centre in canvas
PAR_TOP = 30   # y of top of parrot head

_NOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")

# ── note persistence ──────────────────────────────────────────────────────────

def _new_id():
    return str(uuid.uuid4())


def _load_notes():
    if os.path.exists(_NOTES_FILE):
        try:
            with open(_NOTES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                notes = data.get("notes", [])
                if isinstance(notes, list):
                    return notes
                # migrate old single-text format
                if isinstance(notes, str) and notes:
                    return [{
                        "id": _new_id(),
                        "content": notes,
                        "reminder": False,
                        "created": time.time(),
                    }]
        except Exception:
            pass
    return []


def _save_notes(notes):
    with open(_NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump({"notes": notes}, f, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────────────────────

class ParrotWindow:
    def __init__(self, root, visible=True):
        """root is the Tk() instance owned by AvatarWindow."""
        self.root = root
        self._drag_x = 0
        self._drag_y = 0
        self._dragging = False
        self._panel = None        # notes-list panel window
        self._tiles_frame = None  # Frame inside panel holding tiles
        self._tiles_cv = None     # Canvas inside panel for scrolling
        self._editor = None       # currently-open note editor window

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
        saved_x = get_setting("parrot_x")
        saved_y = get_setting("parrot_y")
        x = int(saved_x) if saved_x is not None else max(0, sw - PW - 12 - 680)
        y = int(saved_y) if saved_y is not None else sh - PH - 52
        self.win.geometry(f"{PW}x{PH}+{x}+{y}")

        self.canvas = tk.Canvas(
            self.win, width=PW, height=PH,
            bg=TRANSPARENT, highlightthickness=0,
        )
        self.canvas.pack()

        # Canvas-level bindings (survive redraws)
        self.canvas.bind("<Button-1>",        self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

        self._draw_parrot()
        self._schedule_blink()
        self._schedule_reminders()

    # ---------------------------------------------------------------- drawing
    # All offsets are 50 % of the original design (original was 170×220).

    def _draw_parrot(self, blinking=False):
        self.canvas.delete("parrot")
        c  = self.canvas
        cx = PAR_CX
        ty = PAR_TOP

        BODY  = "#27AE60"
        DARK  = "#1a6b3a"
        BLUE  = "#2980B9"
        RED   = "#E74C3C"
        BEAK  = "#E67E22"
        BEAK2 = "#CA6F1E"
        RING  = "#F1C40F"
        PERCH = "#8B6914"
        PDARK = "#5a3e1b"
        FOOT  = "#E67E22"
        TAIL1 = "#E74C3C"
        TAIL2 = "#2980B9"
        TAIL3 = "#27AE60"

        # ── perch ─────────────────────────────────────────────────────────────
        c.create_rectangle(cx-26, ty+59, cx+26, ty+63,
                           fill=PERCH, outline=PDARK, width=1, tags="parrot")
        c.create_line(cx, ty+63, cx, ty+75,
                      fill=PERCH, width=2, tags="parrot")

        # ── tail feathers ─────────────────────────────────────────────────────
        c.create_polygon(cx-7, ty+56, cx-12, ty+79, cx-2, ty+57,
                         fill=TAIL1, outline=DARK, width=1, tags="parrot")
        c.create_polygon(cx-1, ty+57, cx-2, ty+82, cx+4, ty+57,
                         fill=TAIL2, outline=DARK, width=1, tags="parrot")
        c.create_polygon(cx+4, ty+57, cx+11, ty+79, cx+9, ty+57,
                         fill=TAIL3, outline=DARK, width=1, tags="parrot")

        # ── body ──────────────────────────────────────────────────────────────
        c.create_oval(cx-15, ty+24, cx+15, ty+60,
                      fill=BODY, outline=DARK, width=1, tags="parrot")

        # ── left wing patch ───────────────────────────────────────────────────
        c.create_polygon(cx-15, ty+30, cx-27, ty+41, cx-16, ty+54,
                         fill=BLUE, outline=DARK, width=1, tags="parrot")
        c.create_polygon(cx-15, ty+33, cx-25, ty+42, cx-16, ty+51,
                         fill=RED, outline="", tags="parrot")

        # ── head ──────────────────────────────────────────────────────────────
        c.create_oval(cx-13, ty, cx+13, ty+26,
                      fill=BODY, outline=DARK, width=1, tags="parrot")

        # ── hooked beak ───────────────────────────────────────────────────────
        c.create_polygon(cx+5, ty+12, cx+17, ty+14, cx+13, ty+19,
                         fill=BEAK, outline=BEAK2, width=1, tags="parrot")
        c.create_polygon(cx+6, ty+15, cx+15, ty+16, cx+9, ty+19,
                         fill="#F0A030", outline="", tags="parrot")

        # ── eye ring ──────────────────────────────────────────────────────────
        c.create_oval(cx-3, ty+7, cx+7, ty+16,
                      fill=RING, outline=DARK, width=1, tags="parrot")

        if blinking:
            c.create_arc(cx-2, ty+9, cx+6, ty+15,
                         start=0, extent=180,
                         fill="#1a0a00", outline="", tags="parrot")
        else:
            c.create_oval(cx-2, ty+8, cx+6, ty+15,
                          fill="#1a0a00", outline="", tags="parrot")
            c.create_oval(cx-1, ty+9, cx+1, ty+11,
                          fill="white", outline="", tags="parrot")

        # ── feet ──────────────────────────────────────────────────────────────
        c.create_line(cx-4, ty+60, cx-7, ty+64, fill=FOOT, width=1.5, tags="parrot")
        c.create_line(cx-7, ty+64, cx-10, ty+63, fill=FOOT, width=1.5, tags="parrot")
        c.create_line(cx-7, ty+64, cx-7, ty+67, fill=FOOT, width=1.5, tags="parrot")
        c.create_line(cx+4, ty+60, cx+7, ty+64, fill=FOOT, width=1.5, tags="parrot")
        c.create_line(cx+7, ty+64, cx+10, ty+63, fill=FOOT, width=1.5, tags="parrot")
        c.create_line(cx+7, ty+64, cx+7, ty+67, fill=FOOT, width=1.5, tags="parrot")

        # ── label ─────────────────────────────────────────────────────────────
        c.create_text(cx, ty+81, text="(*squawk*)",
                      font=("Segoe UI", 6), fill="#888888", tags="parrot")

    # ---------------------------------------------------------------- animation

    def _schedule_blink(self):
        self.root.after(random.randint(3000, 6500), self._blink)

    def _blink(self):
        if not self._dragging:
            self._draw_parrot(blinking=True)
            self.root.after(120, lambda: self._draw_parrot(blinking=False))
        self._schedule_blink()

    # ---------------------------------------------------------------- drag / click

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
            if self._panel and self._panel.winfo_exists():
                self._reposition_panel()

    def _on_release(self, event):
        was_dragging = self._dragging
        self._dragging = False
        if was_dragging:
            set_setting("parrot_x", self.win.winfo_x())
            set_setting("parrot_y", self.win.winfo_y())
        else:
            self._toggle_panel()

    # ---------------------------------------------------------------- panel

    def _toggle_panel(self):
        if self._panel and self._panel.winfo_exists():
            self._close_panel()
        else:
            self._open_panel()

    def _reposition_panel(self):
        if not (self._panel and self._panel.winfo_exists()):
            return
        px = self.win.winfo_x()
        py = self.win.winfo_y()
        NW = self._panel.winfo_width()
        nx = px - NW - 6
        if nx < 0:
            nx = px + PW + 6
        self._panel.geometry(f"+{nx}+{py}")

    def _open_panel(self):
        NW, NH = 340, 480

        nw = tk.Toplevel(self.root)
        nw.overrideredirect(True)
        nw.wm_attributes("-topmost", True)
        nw.configure(bg="#FEFEFE")

        px = self.win.winfo_x()
        py = self.win.winfo_y()
        nx = px - NW - 6
        if nx < 0:
            nx = px + PW + 6
        nw.geometry(f"{NW}x{NH}+{nx}+{py}")

        # ── title bar ─────────────────────────────────────────────────────────
        title_bar = tk.Frame(nw, bg="#3a5a8a", height=36)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar, text="  \U0001F4CB  My Notes",
            bg="#3a5a8a", fg="white",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", pady=5)

        close_btn = tk.Label(
            title_bar, text="  \u2715  ",
            bg="#3a5a8a", fg="white",
            font=("Segoe UI", 11, "bold"), cursor="hand2",
        )
        close_btn.pack(side="right", pady=2)
        close_btn.bind("<Button-1>", lambda e: self._close_panel())
        close_btn.bind("<Enter>", lambda e: close_btn.config(bg="#c0392b"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(bg="#3a5a8a"))

        add_btn = tk.Label(
            title_bar, text="  +  ",
            bg="#3a5a8a", fg="white",
            font=("Segoe UI", 15, "bold"), cursor="hand2",
        )
        add_btn.pack(side="right", pady=2)
        add_btn.bind("<Button-1>", lambda e: self._new_note())
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg="#2c4570"))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg="#3a5a8a"))

        # title bar drag
        _ndx, _ndy = [0], [0]

        def nb_press(e):
            _ndx[0] = e.x_root - nw.winfo_x()
            _ndy[0] = e.y_root - nw.winfo_y()

        def nb_drag(e):
            nw.geometry(f"+{e.x_root - _ndx[0]}+{e.y_root - _ndy[0]}")

        title_bar.bind("<Button-1>", nb_press)
        title_bar.bind("<B1-Motion>", nb_drag)

        # ── scrollable tiles area ─────────────────────────────────────────────
        outer = tk.Frame(nw, bg="#f4f4f4")
        outer.pack(fill="both", expand=True)

        cv = tk.Canvas(outer, bg="#f4f4f4", highlightthickness=0)
        sb = tk.Scrollbar(outer, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=sb.set)

        sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)

        tiles_frame = tk.Frame(cv, bg="#f4f4f4")
        win_id = cv.create_window((0, 0), window=tiles_frame, anchor="nw")

        def on_tiles_configure(e):
            cv.configure(scrollregion=cv.bbox("all"))

        def on_cv_configure(e):
            cv.itemconfig(win_id, width=e.width)

        tiles_frame.bind("<Configure>", on_tiles_configure)
        cv.bind("<Configure>", on_cv_configure)

        def on_mousewheel(e):
            cv.yview_scroll(int(-1 * (e.delta / 120)), "units")

        cv.bind("<MouseWheel>", on_mousewheel)
        tiles_frame.bind("<MouseWheel>", on_mousewheel)

        self._panel = nw
        self._tiles_frame = tiles_frame
        self._tiles_cv = cv

        self._refresh_tiles()

    def _close_panel(self):
        if self._panel and self._panel.winfo_exists():
            self._panel.destroy()
        self._panel = None
        self._tiles_frame = None
        self._tiles_cv = None

    # ---------------------------------------------------------------- tiles

    def _refresh_tiles(self):
        if not (self._panel and self._panel.winfo_exists()):
            return

        for w in self._tiles_frame.winfo_children():
            w.destroy()

        notes = _load_notes()

        if not notes:
            tk.Label(
                self._tiles_frame,
                text="No notes yet.\nClick  +  to add one.",
                bg="#f4f4f4", fg="#999",
                font=("Segoe UI", 10), justify="center",
            ).pack(pady=50)
            return

        for note in notes:
            self._create_tile(note)

    def _create_tile(self, note):
        note_id = note["id"]
        content  = note.get("content", "")
        lines    = content.split("\n")

        title_text = (lines[0][:38] if lines[0] else "Untitled")
        preview_text = ""
        if len(lines) > 1:
            preview_text = " ".join(l for l in lines[1:] if l)[:60]

        reminder_on = note.get("reminder", False)

        # ── outer tile ────────────────────────────────────────────────────────
        tile = tk.Frame(
            self._tiles_frame, bg="white",
            highlightbackground="#ddd", highlightthickness=1,
        )
        tile.pack(fill="x", padx=8, pady=4)

        # ── left content (click → open editor) ────────────────────────────────
        content_f = tk.Frame(tile, bg="white", cursor="hand2")
        content_f.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        title_lbl = tk.Label(
            content_f, text=title_text, bg="white", fg="#1a1a1a",
            font=("Segoe UI", 10, "bold"), anchor="w",
        )
        title_lbl.pack(fill="x")

        if preview_text:
            prev_lbl = tk.Label(
                content_f, text=preview_text, bg="white", fg="#888",
                font=("Segoe UI", 9), anchor="w",
            )
            prev_lbl.pack(fill="x")

        # ── right reminder bell ────────────────────────────────────────────────
        bell_fg = "#E67E22" if reminder_on else "#cccccc"
        bell_btn = tk.Label(
            tile, text="\U0001F514",
            bg="white", fg=bell_fg,
            font=("Segoe UI", 13), cursor="hand2", padx=6,
        )
        bell_btn.pack(side="right", padx=2)

        # bindings
        def open_editor(e, nid=note_id):
            self._open_note_editor(nid)

        def toggle_reminder(e, nid=note_id):
            ns = _load_notes()
            for n in ns:
                if n["id"] == nid:
                    n["reminder"] = not n.get("reminder", False)
                    break
            _save_notes(ns)
            self._refresh_tiles()
            return "break"   # prevent propagation to tile

        bell_btn.bind("<Button-1>", toggle_reminder)

        for w in [content_f, title_lbl]:
            w.bind("<Button-1>", open_editor)
        if preview_text:
            # prev_lbl was just created; bind after pack
            for child in content_f.winfo_children():
                child.bind("<Button-1>", open_editor)

    # ---------------------------------------------------------------- editor

    def _new_note(self):
        ns = _load_notes()
        new_note = {
            "id": _new_id(),
            "content": "",
            "reminder": False,
            "created": time.time(),
        }
        ns.append(new_note)
        _save_notes(ns)
        self._refresh_tiles()
        self._open_note_editor(new_note["id"])

    def _open_note_editor(self, note_id):
        ns = _load_notes()
        note = next((n for n in ns if n["id"] == note_id), None)
        if note is None:
            return

        # Close any existing editor
        if self._editor and self._editor.winfo_exists():
            self._editor.destroy()

        EW, EH = 340, 420

        if self._panel and self._panel.winfo_exists():
            ex = self._panel.winfo_x() + 20
            ey = self._panel.winfo_y() + 20
        else:
            ex = self.win.winfo_x()
            ey = max(0, self.win.winfo_y() - EH - 10)

        ew = tk.Toplevel(self.root)
        ew.overrideredirect(True)
        ew.wm_attributes("-topmost", True)
        ew.configure(bg="#FEFEFE")
        ew.geometry(f"{EW}x{EH}+{ex}+{ey}")
        self._editor = ew

        # ── title bar ─────────────────────────────────────────────────────────
        title_bar = tk.Frame(ew, bg="#27AE60", height=34)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar, text="  \u270F  Edit Note",
            bg="#27AE60", fg="white",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", pady=5)

        close_btn = tk.Label(
            title_bar, text="  \u2715  ",
            bg="#27AE60", fg="white",
            font=("Segoe UI", 11, "bold"), cursor="hand2",
        )
        close_btn.pack(side="right", pady=2)

        del_btn = tk.Label(
            title_bar, text="  \U0001F5D1  ",
            bg="#27AE60", fg="white",
            font=("Segoe UI", 11), cursor="hand2",
        )
        del_btn.pack(side="right", pady=2)

        _dx, _dy = [0], [0]

        def eb_press(e):
            _dx[0] = e.x_root - ew.winfo_x()
            _dy[0] = e.y_root - ew.winfo_y()

        def eb_drag(e):
            ew.geometry(f"+{e.x_root - _dx[0]}+{e.y_root - _dy[0]}")

        title_bar.bind("<Button-1>", eb_press)
        title_bar.bind("<B1-Motion>", eb_drag)

        # ── text area ─────────────────────────────────────────────────────────
        txt = scrolledtext.ScrolledText(
            ew, wrap="word",
            font=("Segoe UI", 10),
            bg="#FFFEF7", fg="#1a1a1a",
            relief="flat", padx=10, pady=8,
            insertbackground="#1a1a1a",
            selectbackground="#b3d1ff",
        )
        txt.pack(fill="both", expand=True, padx=6, pady=(4, 0))
        txt.insert("1.0", note.get("content", ""))
        txt.focus_set()

        # ── bottom bar ────────────────────────────────────────────────────────
        bottom = tk.Frame(ew, bg="#f0f0f0", height=38)
        bottom.pack(fill="x")
        bottom.pack_propagate(False)

        saved_lbl = tk.Label(
            bottom, text="", bg="#f0f0f0", fg="#27AE60",
            font=("Segoe UI", 8, "italic"),
        )
        saved_lbl.pack(side="left", padx=10)

        def save():
            content = txt.get("1.0", "end-1c")
            current = _load_notes()
            for n in current:
                if n["id"] == note_id:
                    n["content"] = content
                    break
            _save_notes(current)
            self._refresh_tiles()
            saved_lbl.config(text="saved!")
            if ew.winfo_exists():
                ew.after(1800, lambda: saved_lbl.config(text="") if ew.winfo_exists() else None)

        def close_editor():
            save()
            ew.destroy()
            self._editor = None

        def delete_note():
            current = _load_notes()
            current = [n for n in current if n["id"] != note_id]
            _save_notes(current)
            ew.destroy()
            self._editor = None
            self._refresh_tiles()

        close_btn.bind("<Button-1>", lambda e: close_editor())
        del_btn.bind("<Button-1>", lambda e: delete_note())
        txt.bind("<Control-s>", lambda e: (save(), "break"))

        save_btn = tk.Button(
            bottom, text="Save",
            command=save,
            bg="#27AE60", fg="white",
            activebackground="#1e8449", activeforeground="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14, cursor="hand2",
        )
        save_btn.pack(side="right", padx=8, pady=5)

    # ---------------------------------------------------------------- reminders

    def _schedule_reminders(self):
        self.root.after(3_600_000, self._check_reminders)   # every 1 hour

    def _check_reminders(self):
        ns = _load_notes()
        due = [n for n in ns if n.get("reminder", False)]
        if due:
            note = random.choice(due)
            content = note.get("content", "")
            preview = (content.split("\n")[0][:45] or "a note")
            self._show_reminder_popup(preview)
        self._schedule_reminders()

    def _show_reminder_popup(self, text):
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.wm_attributes("-topmost", True)
        popup.configure(bg="#FFF9C4")

        frame = tk.Frame(popup, bg="#FFF9C4", padx=12, pady=10)
        frame.pack()

        tk.Label(
            frame, text="\U0001F514  Reminder",
            bg="#FFF9C4", fg="#E67E22",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        tk.Label(
            frame, text=text,
            bg="#FFF9C4", fg="#1a1a1a",
            font=("Segoe UI", 9), wraplength=210, justify="left",
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            frame, text="(click to dismiss)",
            bg="#FFF9C4", fg="#aaa",
            font=("Segoe UI", 7, "italic"),
        ).pack(anchor="e", pady=(4, 0))

        # Position above the parrot
        popup.update_idletasks()
        pw = popup.winfo_reqwidth()
        ph = popup.winfo_reqheight()
        px = self.win.winfo_x()
        py = self.win.winfo_y()
        popup_x = max(0, px - pw // 2 + PW // 2)
        popup_y = max(0, py - ph - 12)
        popup.geometry(f"+{popup_x}+{popup_y}")

        # Dismiss on click or after 7 s
        frame.bind("<Button-1>", lambda e: popup.destroy())
        popup.after(7000, lambda: popup.destroy() if popup.winfo_exists() else None)
