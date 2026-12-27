import hashlib
import os
import sqlite3
import threading

from .errors import NetworkError


class OffsetEngine:
    def __init__(self, path=None, key=None):
        if path is None:
            path = os.path.join(os.getcwd(), ".rubkey.db")
        self.path = path
        self.key = key or "default"
        self._lock = threading.RLock()
        self._conn = None
        self._cache = None
        self._open()

    def _open(self):
        try:
            self._conn = sqlite3.connect(self.path, check_same_thread=False)
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS offsets ("
                "key TEXT PRIMARY KEY, offset_id TEXT, drained INTEGER DEFAULT 0)"
            )
            self._conn.commit()
        except sqlite3.Error as e:
            raise NetworkError(f"cannot open offset database {self.path}: {e}")

    def load(self):
        with self._lock:
            if self._cache is not None:
                return self._cache
            if self._conn is None:
                self._open()
            row = self._conn.execute(
                "SELECT offset_id, drained FROM offsets WHERE key = ?", (self.key,)
            ).fetchone()
            if row is None:
                self._cache = (None, False)
            else:
                self._cache = (self._clean(row[0]), bool(row[1]))
            return self._cache

    @staticmethod
    def _clean(value):
        if value is None:
            return None
        value = str(value).strip()
        if not value or value in ("0", "None"):
            return None
        return value

    def _sync_cache(self):
        row = self._conn.execute(
            "SELECT offset_id, drained FROM offsets WHERE key = ?", (self.key,)
        ).fetchone()
        if row is None:
            self._cache = (None, False)
        else:
            self._cache = (self._clean(row[0]), bool(row[1]))

    def save(self, offset_id, drained=None):
        with self._lock:
            if self._conn is None:
                self._open()
            value = self._clean(offset_id) or ""
            if drained is None:
                self._conn.execute(
                    "INSERT INTO offsets (key, offset_id, drained) VALUES (?, ?, 0) "
                    "ON CONFLICT(key) DO UPDATE SET offset_id = excluded.offset_id",
                    (self.key, value),
                )
            else:
                self._conn.execute(
                    "INSERT OR REPLACE INTO offsets (key, offset_id, drained) VALUES (?, ?, ?)",
                    (self.key, value, int(drained)),
                )
            self._conn.commit()
            self._sync_cache()

    def mark_drained(self):
        with self._lock:
            if self._conn is None:
                self._open()
            current, _ = self.load()
            self._conn.execute(
                "INSERT OR REPLACE INTO offsets (key, offset_id, drained) VALUES (?, ?, 1)",
                (self.key, current or ""),
            )
            self._conn.commit()
            self._sync_cache()

    def token_key(self, token):
        return hashlib.sha256(token.encode()).hexdigest()[:16]

    def reset(self):
        with self._lock:
            if self._conn is None:
                self._open()
            self._conn.execute("DELETE FROM offsets WHERE key = ?", (self.key,))
            self._conn.commit()
            self._cache = (None, False)

    def close(self):
        with self._lock:
            if self._conn is not None:
                self._conn.close()
                self._conn = None
            self._cache = None
