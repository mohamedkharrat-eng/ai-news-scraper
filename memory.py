import sqlite3
from datetime import date
from pathlib import Path

# The database is in your user folder, so get-news works from any folder
DB_PATH = Path.home() / ".get-news" / "seen.db"


def _connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS seen (url TEXT PRIMARY KEY, title TEXT, first_seen TEXT)"
    )
    return conn


def filter_new(items):
    # Input: list of items
    # Output: the same list without the items already reported before
    conn = _connect()
    seen = {row[0] for row in conn.execute("SELECT url FROM seen")}
    conn.close()
    return [item for item in items if item["url"] not in seen]


def mark_reported(items):
    # Input: list of items that are now in the news file
    # Output: nothing (the links are saved in the database)
    conn = _connect()
    with conn:  # saves the changes at the end of the block
        conn.executemany(
            "INSERT OR IGNORE INTO seen VALUES (?, ?, ?)",
            [(i["url"], i["title"], date.today().isoformat()) for i in items],
        )
    conn.close()


def reset():
    # Input: nothing
    # Output: nothing (the memory file is deleted)
    DB_PATH.unlink(missing_ok=True)