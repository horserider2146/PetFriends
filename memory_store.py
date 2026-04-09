"""SQLite-based memory store for personalization."""

import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "mirror_bot.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                message TEXT NOT NULL,
                mode TEXT NOT NULL,
                context TEXT,
                reaction TEXT
            );

            CREATE TABLE IF NOT EXISTS usage_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                hour INTEGER NOT NULL,
                app_name TEXT,
                active BOOLEAN
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
        """)
        # Default settings
        defaults = {
            "mode": "default",
            "min_interval": "20",
            "max_interval": "60",
            "enabled": "true",
            "reactions": json.dumps({"thumbs_up": 0, "meh": 0, "skull": 0}),
        }
        for k, v in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v)
            )


def log_interaction(message, mode, context=None, reaction=None):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO interactions (timestamp, message, mode, context, reaction) VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(), message, mode, context, reaction),
        )


def update_reaction(message, reaction):
    with get_conn() as conn:
        conn.execute(
            "UPDATE interactions SET reaction=? WHERE message=? AND reaction IS NULL ORDER BY id DESC LIMIT 1",
            (reaction, message),
        )
        # Track reaction counts
        reactions = get_setting("reactions")
        data = json.loads(reactions)
        key_map = {"👍": "thumbs_up", "😐": "meh", "💀": "skull"}
        if reaction in key_map:
            data[key_map[reaction]] = data.get(key_map[reaction], 0) + 1
        set_setting("reactions", json.dumps(data))


def log_usage(app_name=None, active=True):
    now = datetime.now()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO usage_stats (timestamp, hour, app_name, active) VALUES (?, ?, ?, ?)",
            (now.isoformat(), now.hour, app_name, active),
        )


def get_setting(key, default=None):
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key, value):
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value))
        )


def get_stats():
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) as c FROM interactions").fetchone()["c"]
        reactions_raw = get_setting("reactions", "{}")
        reactions = json.loads(reactions_raw)
        most_active_hour = conn.execute(
            "SELECT hour, COUNT(*) as c FROM usage_stats GROUP BY hour ORDER BY c DESC LIMIT 1"
        ).fetchone()
        return {
            "total_compliments": total,
            "reactions": reactions,
            "most_active_hour": most_active_hour["hour"] if most_active_hour else None,
        }
