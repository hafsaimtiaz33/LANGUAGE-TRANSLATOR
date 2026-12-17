"""SQLite storage for translation history and statistics."""
import sqlite3
from datetime import datetime, timedelta
from config import DB_PATH


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _conn() as c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_lang TEXT, target_lang TEXT,
                source_text TEXT, translated_text TEXT,
                created_at TEXT)"""
        )


def add(source_lang, target_lang, source_text, translated_text):
    with _conn() as c:
        c.execute(
            "INSERT INTO history (source_lang,target_lang,source_text,translated_text,created_at)"
            " VALUES (?,?,?,?,?)",
            (source_lang, target_lang, source_text, translated_text,
             datetime.now().isoformat(sep=" ", timespec="seconds")),
        )


def all_rows(search=""):
    with _conn() as c:
        if search:
            like = f"%{search}%"
            cur = c.execute(
                "SELECT id,source_lang,target_lang,source_text,translated_text,created_at "
                "FROM history WHERE source_text LIKE ? OR translated_text LIKE ? "
                "ORDER BY id DESC", (like, like))
        else:
            cur = c.execute(
                "SELECT id,source_lang,target_lang,source_text,translated_text,created_at "
                "FROM history ORDER BY id DESC")
        return cur.fetchall()


def delete(row_id):
    with _conn() as c:
        c.execute("DELETE FROM history WHERE id=?", (row_id,))


def clear():
    with _conn() as c:
        c.execute("DELETE FROM history")


def summary():
    with _conn() as c:
        total, chars = c.execute(
            "SELECT COUNT(*), COALESCE(SUM(LENGTH(source_text)),0) FROM history").fetchone()
        today = datetime.now().strftime("%Y-%m-%d")
        today_count = c.execute(
            "SELECT COUNT(*) FROM history WHERE substr(created_at,1,10)=?", (today,)).fetchone()[0]
        langs = c.execute("SELECT COUNT(DISTINCT target_lang) FROM history").fetchone()[0]
        top = c.execute(
            "SELECT target_lang, COUNT(*) n FROM history GROUP BY target_lang "
            "ORDER BY n DESC LIMIT 1").fetchone()
    return {"total": total, "chars": chars, "today": today_count,
            "languages": langs, "top": top[0] if top else "-"}


def by_target(limit=8):
    with _conn() as c:
        return c.execute(
            "SELECT target_lang, COUNT(*) n FROM history GROUP BY target_lang "
            "ORDER BY n DESC LIMIT ?", (limit,)).fetchall()


def last_7_days():
    with _conn() as c:
        rows = dict(c.execute(
            "SELECT substr(created_at,1,10), COUNT(*) FROM history GROUP BY 1").fetchall())
    out = []
    for i in range(6, -1, -1):
        d = datetime.now() - timedelta(days=i)
        out.append((d.strftime("%a"), rows.get(d.strftime("%Y-%m-%d"), 0)))
    return out
