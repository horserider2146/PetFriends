"""Mood engine - internal state that shifts over time."""

import random
import datetime

MOODS = ["cheerful", "judgy", "sleepy", "existential"]

# Maps moods to personality modes
MOOD_MODE_MAP = {
    "cheerful": "soft",
    "judgy": "savage",
    "sleepy": "default",
    "existential": "existential",
}

MOOD_PREFIXES = {
    "cheerful": ["✨", "🌟", "💫", "🌈"],
    "judgy": ["🔍", "👀", "🤔", "📊"],
    "sleepy": ["😴", "🌙", "☕", "💤"],
    "existential": ["🌌", "🪐", "♾️", "🫧"],
}


class MoodEngine:
    def __init__(self):
        self._current_mood = "cheerful"
        self._last_shift = datetime.datetime.now()
        self._shift_interval_hours = random.uniform(1, 3)

    def get_mood(self):
        self._maybe_shift()
        return self._current_mood

    def get_mode_for_mood(self):
        return MOOD_MODE_MAP.get(self._current_mood, "default")

    def get_prefix(self):
        prefixes = MOOD_PREFIXES.get(self._current_mood, ["🪞"])
        return random.choice(prefixes)

    def force_mood(self, mood):
        if mood in MOODS:
            self._current_mood = mood
            self._last_shift = datetime.datetime.now()

    def _maybe_shift(self):
        now = datetime.datetime.now()
        hours_since = (now - self._last_shift).total_seconds() / 3600
        if hours_since >= self._shift_interval_hours:
            # Weight toward current time of day
            hour = now.hour
            if 0 <= hour < 6:
                weights = [0.1, 0.1, 0.7, 0.1]  # sleepy
            elif 6 <= hour < 10:
                weights = [0.5, 0.1, 0.3, 0.1]  # cheerful morning
            elif 14 <= hour < 16:
                weights = [0.2, 0.3, 0.4, 0.1]  # post-lunch slump
            elif 20 <= hour < 24:
                weights = [0.2, 0.2, 0.2, 0.4]  # existential night
            else:
                weights = [0.3, 0.3, 0.2, 0.2]

            self._current_mood = random.choices(MOODS, weights=weights, k=1)[0]
            self._last_shift = now
            self._shift_interval_hours = random.uniform(1, 4)

    @property
    def mood_name(self):
        return self._current_mood
