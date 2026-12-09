"""SQLite 持久化：生词本、查询历史、错题本。"""

from __future__ import annotations

import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .paths import app_data_dir

DEFAULT_DB = app_data_dir() / "data" / "study.db"


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Database:
    """封装所有数据库操作，线程安全（后台线程也会写入历史/单词）。"""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = Path(db_path) if db_path else DEFAULT_DB
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS words (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    word       TEXT NOT NULL UNIQUE,
                    phonetic   TEXT DEFAULT '',
                    cet4_star  INTEGER DEFAULT 0,
                    cet6_star  INTEGER DEFAULT 0,
                    raw_json   TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS search_history (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    word       TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quiz_errors (
                    id             INTEGER PRIMARY KEY AUTOINCREMENT,
                    word           TEXT NOT NULL,
                    quiz_type      TEXT NOT NULL,
                    question       TEXT DEFAULT '',
                    user_answer    TEXT DEFAULT '',
                    correct_answer TEXT DEFAULT '',
                    created_at     TEXT NOT NULL
                );
                """
            )
            self._conn.commit()

    # ---------- 生词本 ----------
    def upsert_word(self, word: str, phonetic: str, cet4_star: int,
                    cet6_star: int, raw_json: str) -> None:
        """新增或更新一个单词（以 word 为唯一键）。"""
        word = word.strip().lower()
        now = _now()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO words (word, phonetic, cet4_star, cet6_star, raw_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(word) DO UPDATE SET
                    phonetic=excluded.phonetic,
                    cet4_star=excluded.cet4_star,
                    cet6_star=excluded.cet6_star,
                    raw_json=excluded.raw_json,
                    updated_at=excluded.updated_at
                """,
                (word, phonetic, cet4_star, cet6_star, raw_json, now, now),
            )
            self._conn.commit()

    def get_word(self, word: str) -> Optional[dict[str, Any]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM words WHERE word = ?", (word.strip().lower(),)
            ).fetchone()
        return dict(row) if row else None

    def list_words(self, keyword: str = "", limit: int = 500) -> list[dict[str, Any]]:
        keyword = (keyword or "").strip().lower()
        with self._lock:
            if keyword:
                rows = self._conn.execute(
                    "SELECT * FROM words WHERE word LIKE ? ORDER BY updated_at DESC LIMIT ?",
                    (f"%{keyword}%", limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM words ORDER BY updated_at DESC LIMIT ?", (limit,)
                ).fetchall()
        return [dict(r) for r in rows]

    def delete_word(self, word_id: int) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM words WHERE id = ?", (word_id,))
            self._conn.commit()

    def count_words(self) -> int:
        with self._lock:
            return self._conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]

    # ---------- 历史 ----------
    def add_history(self, word: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO search_history (word, created_at) VALUES (?, ?)",
                (word.strip().lower(), _now()),
            )
            self._conn.commit()

    def recent_history(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM search_history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    # ---------- 错题本 ----------
    def add_error(self, word: str, quiz_type: str, question: str,
                  user_answer: str, correct_answer: str) -> None:
        with self._lock:
            self._conn.execute(
                """INSERT INTO quiz_errors
                   (word, quiz_type, question, user_answer, correct_answer, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (word.strip().lower(), quiz_type, question, user_answer,
                 correct_answer, _now()),
            )
            self._conn.commit()

    def list_errors(self, word: str = "", limit: int = 500) -> list[dict[str, Any]]:
        word = (word or "").strip().lower()
        with self._lock:
            if word:
                rows = self._conn.execute(
                    "SELECT * FROM quiz_errors WHERE word = ? ORDER BY id DESC LIMIT ?",
                    (word, limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM quiz_errors ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
        return [dict(r) for r in rows]

    def count_errors(self) -> int:
        with self._lock:
            return self._conn.execute("SELECT COUNT(*) FROM quiz_errors").fetchone()[0]

    def close(self) -> None:
        with self._lock:
            self._conn.close()
