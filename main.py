"""Mirror Compliment Bot — entry point."""

import threading
import sys

from memory_store import init_db, get_setting
from mood_engine import MoodEngine
from scheduler import ComplimentScheduler
from tray_icon import start_tray
from avatar_window import AvatarWindow
from dog_window import DogWindow
from parrot_window import ParrotWindow


def main():
    init_db()

    state = {
        "mood_engine": MoodEngine(),
        "enabled": True,
    }

    # System tray (background thread — pystray has its own loop)
    tray_thread = threading.Thread(target=start_tray, args=(state,), daemon=True)
    tray_thread.start()

    # Compliment scheduler (background thread)
    scheduler = ComplimentScheduler(state)
    sched_thread = threading.Thread(target=scheduler.run, daemon=True)
    sched_thread.start()

    # Load saved visibility (default True if never set)
    def _was_visible(key):
        v = get_setting(f"{key}_visible")
        return v != "false"   # absent or "true" → visible

    cat_vis    = _was_visible("cat")
    dog_vis    = _was_visible("dog")
    parrot_vis = _was_visible("parrot")

    state["cat_visible"]    = cat_vis
    state["dog_visible"]    = dog_vis
    state["parrot_visible"] = parrot_vis

    # Avatar window — tkinter mainloop must run on the main thread
    # state["cat_visible"] is read inside AvatarWindow.__init__
    avatar = AvatarWindow(state)
    state["avatar"] = avatar

    # Dog companion — shares the same Tk root (Toplevel)
    dog = DogWindow(avatar.root, visible=dog_vis)
    avatar.set_dog(dog)
    state["dog"] = dog

    # Parrot companion — independent, no connection to cat/dog
    parrot = ParrotWindow(avatar.root, visible=parrot_vis)
    state["parrot"] = parrot

    avatar.run()                   # blocks until window is closed


if __name__ == "__main__":
    main()
