# Mirror Compliment Bot

A lightweight always-on-top desktop companion that lives in your system tray and delivers backhanded compliments throughout the day. Comes with three draggable animal companions: a cat, a dog, and a parrot.

---

## What it does

- A cat avatar sits on your screen and delivers compliments when clicked, or automatically on a timer.
- The cat has four moods (Cheerful, Judgy, Sleepy, Existential) that shift automatically based on time of day and can be forced via the system tray.
- Compliments are context-aware: the bot detects whether you are coding, browsing, working late, or idle and adjusts accordingly.
- A dog companion wags its tail and gets annoyed when the cat invades its space. Clicking the dog sends the cat over immediately.
- A parrot companion opens a tile-based notes panel when clicked. Each note can have an hourly reminder enabled.
- All animal positions and visibility states persist across restarts.
- Reaction buttons (thumbs up, meh, skull) on each compliment are logged to a local SQLite database.

---

## Project structure

```
Bot/
  main.py              -- entry point
  avatar_window.py     -- cat avatar (tkinter window)
  dog_window.py        -- dog companion
  parrot_window.py     -- parrot companion + notes system
  tray_icon.py         -- system tray icon and menu (pystray)
  mood_engine.py       -- mood state machine
  scheduler.py         -- background compliment timer
  compliments.py       -- compliment text pools
  context_listener.py  -- detects active app / time of day / idle state
  memory_store.py      -- SQLite persistence (settings, interactions)
  popup_window.py      -- scheduled compliment toast window
  mirror_bot.db        -- created on first run (SQLite)
  notes.json           -- created on first note save
  requirements.txt
```

---

## Requirements

- Windows 10 or 11
- Python 3.10 or later

---

## Setup

### 1. Install Python

Download and install Python from https://www.python.org/downloads/

During installation, check "Add Python to PATH".

Verify the installation by opening a terminal and running:

```
python --version
```

### 2. Download or clone the project

Place the Bot folder somewhere permanent (e.g. `C:\Users\YourName\Documents\Bot`). Do not run it from Downloads if you plan to auto-start it, since Downloads may be cleaned up.

### 3. Install dependencies

Open a terminal inside the Bot folder and run:

```
pip install -r requirements.txt
```

This installs:
- `pystray` -- system tray icon
- `Pillow` -- image drawing for the tray icon
- `psutil` -- process and idle detection
- `pywin32` -- Windows API access for context detection

### 4. Run the bot

```
python main.py
```

A cat, dog, and parrot will appear on screen. A cat icon will appear in the system tray (bottom-right of taskbar). Right-click the tray icon to access all controls.

---

## Auto-start on Windows login

Windows provides a built-in startup folder. Any shortcut placed there launches automatically when you log in.

### Step 1 -- Open the startup folder

Press `Win + R` to open the Run dialog, then type:

```
shell:startup
```

Press Enter. A File Explorer window opens showing your personal startup folder.

### Step 2 -- Create a shortcut to the bot

Right-click inside the startup folder and select "New > Shortcut".

In the location field, enter the following (adjust the path to match where your Bot folder actually is):

```
pythonw "C:\Users\YourName\Documents\Bot\main.py"
```

`pythonw` is used instead of `python` so no terminal window appears when the bot launches.

Click Next, give the shortcut a name (e.g. "Mirror Bot"), and click Finish.

### Step 3 -- Verify

Log out and log back in (or restart). The bot should start automatically without a terminal window.

If it does not start, right-click the shortcut, go to Properties, and confirm:

- "Target" contains the correct path to `main.py`
- "Start in" is set to the Bot folder (e.g. `C:\Users\YourName\Documents\Bot`)

Setting "Start in" correctly is important because the bot creates `mirror_bot.db` and `notes.json` relative to its own directory.

---

## System tray controls

Right-click the cat icon in the system tray to access:

| Option | Description |
|---|---|
| Enabled (checked) | Toggles the automatic compliment timer on/off |
| Compliment me now | Fires a compliment immediately |
| Mood: Cheerful / Judgy / Sleepy / Existential | Forces the cat into a specific mood |
| Animals > Show Cat | Toggles cat visibility |
| Animals > Show Dog | Toggles dog visibility |
| Animals > Show Parrot | Toggles parrot visibility |
| Quit | Closes the bot cleanly |

Visibility settings are saved and restored the next time the bot starts.

---

## Animal interactions

### Cat

- Click to show or hide a compliment speech bubble.
- Drag to reposition. Position is saved across restarts.
- Mood changes color and eye shape. The mood label is shown below the cat.
- Reaction buttons appear in the bubble: (+1), (..), (rip).

### Dog

- Drag to reposition.
- Click to send the cat over immediately. The cat walks to the dog's location, pokes it, then retreats home.
- The dog displays an annoyed expression and speech bubble while the cat is nearby, and a relief message when it leaves.

### Parrot

- Drag to reposition.
- Click to open or close the notes panel.
- The notes panel shows all saved notes as tiles.
- Each tile displays the first line as a title and the next line(s) as a preview.
- The bell icon on each tile toggles an hourly reminder. When active, the parrot shows a yellow popup above itself every hour with the note's first line.
- Click a tile to open the note editor.
- The editor auto-saves when closed. Ctrl+S saves without closing. The delete button (trash icon) permanently removes the note.
- The "+" button in the panel header creates a new blank note and opens it for editing.

---

## Data storage

All data is stored locally. Nothing is sent over the network.

| File | Contents |
|---|---|
| `mirror_bot.db` | Settings, animal positions, compliment history, reaction counts |
| `notes.json` | All parrot notes with reminder state |

To reset everything, delete both files and restart the bot.

---

## Compliment intervals

The scheduler fires compliments randomly between a minimum and maximum interval. The defaults are 20 to 60 minutes. These can be changed by editing the `settings` table in `mirror_bot.db` directly (keys: `min_interval`, `max_interval`, values in minutes).

The bot skips firing if:
- The bot is disabled via the tray menu.
- The active window is in fullscreen mode.
- The user has been idle for more than 10 minutes.

---

## Troubleshooting

**Bot window does not appear**
Run `python main.py` from a terminal to see any error output.

**Animals are visible even though they were hidden before shutdown**
Make sure you are quitting via the system tray "Quit" option, not by closing a window or ending the process. Graceful quit saves all state.

**`pip install` fails for pywin32**
Run the terminal as Administrator, or use `pip install pywin32 --user`.

**The tray icon is not visible**
Windows may have hidden it. Click the up arrow in the taskbar (system tray overflow) to find it and drag it to the visible area.
