"""Scheduler - fires compliments at random intervals."""

import random
import threading
from context_listener import get_context, is_fullscreen, is_user_idle
from compliments import get_compliment
from memory_store import log_interaction, get_setting


class ComplimentScheduler:
    def __init__(self, state):
        self.state = state
        self._stop = threading.Event()

    def run(self):
        while not self._stop.wait(self._next_delay()):
            if not self.state.get("enabled", True):
                continue
            if is_fullscreen() or is_user_idle(threshold_minutes=10):
                continue
            self._fire()

    def _next_delay(self):
        try:
            lo = int(get_setting("min_interval", "20"))
            hi = int(get_setting("max_interval", "60"))
        except (TypeError, ValueError):
            lo, hi = 20, 60
        return random.uniform(lo * 60, hi * 60)

    def _fire(self):
        context = get_context()
        mood_engine = self.state["mood_engine"]
        mode = mood_engine.get_mode_for_mood()
        prefix = mood_engine.get_prefix()
        msg = get_compliment(mode, context)
        log_interaction(msg, mode, context)

        avatar = self.state.get("avatar")
        if avatar:
            avatar.root.after(0, lambda: avatar.show_toast(f"{prefix} {msg}", msg))

    def stop(self):
        self._stop.set()
