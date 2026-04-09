"""System tray icon using pystray + Pillow."""

import pystray
from PIL import Image, ImageDraw


def _make_icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body = "#F4A460"
    dark = "#5a3e1b"
    d.ellipse([16, 30, 48, 60], fill=body, outline=dark, width=1)
    d.ellipse([12, 8, 52, 42], fill=body, outline=dark, width=1)
    d.polygon([12, 20, 20, 4, 30, 18], fill=body, outline=dark)
    d.polygon([34, 18, 44, 4, 52, 20], fill=body, outline=dark)
    d.ellipse([18, 16, 28, 26], fill="white", outline=dark)
    d.ellipse([36, 16, 46, 26], fill="white", outline=dark)
    d.ellipse([21, 19, 26, 24], fill=dark)
    d.ellipse([38, 19, 43, 24], fill=dark)
    d.polygon([31, 29, 33, 29, 32, 31], fill="#FF9999")
    return img


def start_tray(state):
    def on_toggle(icon, item):
        state["enabled"] = not state["enabled"]

    def on_mood(mood):
        def _handler(icon, item):
            state["mood_engine"].force_mood(mood)
        return _handler

    def on_compliment_now(icon, item):
        avatar = state.get("avatar")
        if avatar:
            from context_listener import get_context
            from compliments import get_compliment
            from memory_store import log_interaction
            context = get_context()
            mode = state["mood_engine"].get_mode_for_mood()
            prefix = state["mood_engine"].get_prefix()
            msg = get_compliment(mode, context)
            log_interaction(msg, mode, context)
            avatar.root.after(0, lambda: avatar.show_toast(f"{prefix} {msg}", msg))

    # ── animal visibility toggles ──────────────────────────────────────────────

    def _toggle_animal(key, get_win_fn):
        """Return a pystray handler that shows/hides the given window."""
        def _handler(icon, item):
            from memory_store import set_setting
            avatar = state.get("avatar")
            if not avatar:
                return
            visible = state.get(f"{key}_visible", True)
            new_visible = not visible
            state[f"{key}_visible"] = new_visible
            set_setting(f"{key}_visible", "true" if new_visible else "false")
            win = get_win_fn()
            if win is None:
                return
            if new_visible:
                avatar.root.after(0, win.deiconify)
            else:
                avatar.root.after(0, win.withdraw)
        return _handler

    def get_cat_win():
        av = state.get("avatar")
        return av.root if av else None

    def get_dog_win():
        d = state.get("dog")
        return d.win if d else None

    def get_parrot_win():
        p = state.get("parrot")
        return p.win if p else None

    on_toggle_cat    = _toggle_animal("cat",    get_cat_win)
    on_toggle_dog    = _toggle_animal("dog",    get_dog_win)
    on_toggle_parrot = _toggle_animal("parrot", get_parrot_win)

    # ──────────────────────────────────────────────────────────────────────────

    def on_quit(icon, item):
        state["enabled"] = False
        avatar = state.get("avatar")
        if avatar:
            avatar.root.after(0, avatar.root.destroy)
        icon.stop()

    icon = pystray.Icon(
        "MirrorBot",
        _make_icon(),
        "Mirror Compliment Bot",
        menu=pystray.Menu(
            pystray.MenuItem(
                "Enabled",
                on_toggle,
                checked=lambda item: state.get("enabled", True),
            ),
            pystray.MenuItem("Compliment me now", on_compliment_now),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Mood: Cheerful",    on_mood("cheerful")),
            pystray.MenuItem("Mood: Judgy",        on_mood("judgy")),
            pystray.MenuItem("Mood: Sleepy",       on_mood("sleepy")),
            pystray.MenuItem("Mood: Existential",  on_mood("existential")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Animals",
                pystray.Menu(
                    pystray.MenuItem(
                        "Show Cat",
                        on_toggle_cat,
                        checked=lambda item: state.get("cat_visible", True),
                    ),
                    pystray.MenuItem(
                        "Show Dog",
                        on_toggle_dog,
                        checked=lambda item: state.get("dog_visible", True),
                    ),
                    pystray.MenuItem(
                        "Show Parrot",
                        on_toggle_parrot,
                        checked=lambda item: state.get("parrot_visible", True),
                    ),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", on_quit),
        ),
    )
    icon.run()
