"""Cơ sở dữ liệu SQLite: tài khoản, phiên, báo cáo, thao tác duyệt, trạng thái, cấu hình, nhật ký."""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
INSTANCE = Path(__file__).resolve().parent / "instance"
DEFAULT_DB = INSTANCE / "sre.sqlite3"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  role TEXT NOT NULL,
  pw_hash TEXT NOT NULL,
  active INTEGER NOT NULL DEFAULT 1,
  failed INTEGER NOT NULL DEFAULT 0,
  locked_until REAL NOT NULL DEFAULT 0,
  created_at REAL NOT NULL,
  last_login REAL
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at REAL NOT NULL,
  last_seen REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS reports (
  report_id TEXT PRIMARY KEY,
  data TEXT NOT NULL,
  source TEXT NOT NULL,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS review (
  det_key TEXT PRIMARY KEY,
  decision TEXT,
  cls TEXT,
  user_id INTEGER,
  at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS status (
  pid TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  user_id INTEGER,
  at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pid TEXT NOT NULL,
  text TEXT NOT NULL,
  at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS config (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  at REAL NOT NULL,
  username TEXT,
  role TEXT,
  action TEXT NOT NULL,
  detail TEXT,
  ip TEXT
);
CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  level TEXT NOT NULL,
  scope TEXT NOT NULL,
  sender TEXT NOT NULL,
  at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
"""


def default_config() -> dict:
    decision = yaml.safe_load((ROOT / "configs" / "decision.yaml").read_text(encoding="utf-8"))
    severity = yaml.safe_load((ROOT / "configs" / "severity.yaml").read_text(encoding="utf-8"))
    return {
        "accept": decision["confidence"]["accept"],
        "review": decision["confidence"]["review"],
        "min_sightings": decision["alert"]["min_sightings"],
        "radius_m": 15,
        "thresholds": severity["thresholds_area_ratio"],
        "weights": severity["class_weights"],
        "sevFactor": {"1": 0.4, "2": 0.7, "3": 1.0},
    }


class Database:
    """Một kết nối SQLite dùng chung, khoá bằng threading.Lock (máy chủ nhiều luồng)."""

    def __init__(self, path: Path | str = DEFAULT_DB):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        if self.path != ":memory:":
            self.conn.execute("PRAGMA journal_mode = WAL")
        self.lock = threading.RLock()
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    # ---------- tiện ích ----------
    def q(self, sql: str, args=()):
        with self.lock:
            return self.conn.execute(sql, args).fetchall()

    def one(self, sql: str, args=()):
        rows = self.q(sql, args)
        return rows[0] if rows else None

    def run(self, sql: str, args=()):
        with self.lock:
            cur = self.conn.execute(sql, args)
            self.conn.commit()
            return cur

    def tx(self):
        """Dùng: with db.tx() as c: c.execute(...) — ghi nguyên khối rồi tăng rev."""
        db = self

        class _Tx:
            def __enter__(self):
                db.lock.acquire()
                return db.conn

            def __exit__(self, exc_type, exc, tb):
                try:
                    if exc_type is None:
                        db.conn.execute("INSERT INTO meta(key, value) VALUES('rev', '1') ON CONFLICT(key) DO UPDATE SET value = CAST(value AS INTEGER) + 1")
                        db.conn.commit()
                    else:
                        db.conn.rollback()
                finally:
                    db.lock.release()
                return False
        return _Tx()

    def rev(self) -> int:
        row = self.one("SELECT value FROM meta WHERE key = 'rev'")
        return int(row["value"]) if row else 0

    def audit(self, user, action: str, detail: str = "", ip: str = ""):
        self.run("INSERT INTO audit_log(at, username, role, action, detail, ip) VALUES(?,?,?,?,?,?)",
                 (time.time(), user["username"] if user else None, user["role"] if user else None, action, detail, ip))

    # ---------- dữ liệu nghiệp vụ ----------
    def config(self) -> dict:
        row = self.one("SELECT data FROM config WHERE id = 1")
        return json.loads(row["data"]) if row else default_config()

    def seeded(self) -> bool:
        return bool(self.one("SELECT 1 FROM reports LIMIT 1"))

    def seed_reports(self):
        mock = json.loads((ROOT / "demo" / "mock_reports.json").read_text(encoding="utf-8"))
        with self.tx() as c:
            for r in mock["reports"]:
                r["image"] = Path(r["image_url"]).name
                c.execute("INSERT OR IGNORE INTO reports(report_id, data, source, created_at) VALUES(?,?,?,?)",
                          (r["report_id"], json.dumps(r, ensure_ascii=False), "seed", time.time()))
            c.execute("INSERT OR IGNORE INTO config(id, data) VALUES(1, ?)", (json.dumps(default_config()),))

    def reports(self) -> list[dict]:
        return [json.loads(r["data"]) for r in self.q("SELECT data FROM reports ORDER BY created_at, rowid")]

    def report_ids(self) -> set[str]:
        return {r["report_id"] for r in self.q("SELECT report_id FROM reports")}
