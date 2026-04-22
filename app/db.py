from pathlib import Path
import sqlite3
from typing import Any, Dict, List, Optional
import json
import time

DB_PATH = Path(__file__).resolve().parent.parent / "phish_demo.db"

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS messages (
  id            TEXT PRIMARY KEY,
  ts            INTEGER NOT NULL,
  channel       TEXT NOT NULL,
  sender_name   TEXT,
  sender_email  TEXT,
  subject       TEXT,
  body          TEXT,
  signature     TEXT UNIQUE,
  prob          REAL NOT NULL,
  label         INTEGER NOT NULL,
  features_json TEXT NOT NULL,
  reasons_json  TEXT NOT NULL,
  gmail_message_id TEXT,
  email_timestamp INTEGER
);

CREATE TABLE IF NOT EXISTS feedback (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  message_id   TEXT NOT NULL,
  label        INTEGER NOT NULL,
  ts           INTEGER NOT NULL,
  FOREIGN KEY(message_id) REFERENCES messages(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS traces (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           INTEGER NOT NULL,
  event        TEXT NOT NULL,
  payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_snapshots (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           INTEGER NOT NULL,
  weights_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_current (
  key TEXT PRIMARY KEY,
  weights_json TEXT NOT NULL
);
"""

def connect() -> sqlite3.Connection:
  con = sqlite3.connect(DB_PATH)
  con.row_factory = sqlite3.Row
  return con

def init_db():
  con = connect()
  with con:
    con.executescript(SCHEMA)
  con.close()

def get_current_weights():
  con = connect()
  try:
    cur = con.execute("SELECT weights_json FROM model_current WHERE key='weights'")
    row = cur.fetchone()
    return json.loads(row["weights_json"]) if row else None
  finally:
    con.close()

def set_current_weights(weights: Dict[str, float]):
  con = connect()
  with con:
    js = json.dumps(weights)
    con.execute(
      "INSERT INTO model_current(key, weights_json) VALUES('weights', ?) "
      "ON CONFLICT(key) DO UPDATE SET weights_json=excluded.weights_json",
      (js,)
    )
    con.execute("INSERT INTO model_snapshots(ts, weights_json) VALUES(?,?)",
                (int(time.time()), js))
  con.close()

def upsert_message(rec: Dict[str, Any]):
  """Insert or update by signature; returns (message_id, dedup:bool)."""
  con = connect()
  with con:
    cur = con.execute("SELECT id FROM messages WHERE signature=?", (rec["signature"],))
    row = cur.fetchone()
    if row:
      rec["id"] = row["id"]
      con.execute("""
        UPDATE messages SET ts=?, channel=?, sender_name=?, sender_email=?, subject=?, body=?,
               prob=?, label=?, features_json=?, reasons_json=?, gmail_message_id=?, email_timestamp=?
        WHERE id=?""",
        (rec["ts"], rec["channel"], rec.get("sender_name"), rec.get("sender_email"),
         rec.get("subject"), rec.get("body"), rec["prob"], rec["label"],
         json.dumps(rec["features"]), json.dumps(rec["reasons"]), 
         rec.get("gmail_message_id"), rec.get("email_timestamp"), rec["id"])
      )
      return rec["id"], True
    con.execute("""
      INSERT INTO messages (id, ts, channel, sender_name, sender_email, subject, body, signature,
                            prob, label, features_json, reasons_json, gmail_message_id, email_timestamp)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (rec["id"], rec["ts"], rec["channel"], rec.get("sender_name"), rec.get("sender_email"),
       rec.get("subject"), rec.get("body"), rec["signature"], rec["prob"], rec["label"],
       json.dumps(rec["features"]), json.dumps(rec["reasons"]), rec.get("gmail_message_id"), rec.get("email_timestamp"))
    )
    return rec["id"], False

def list_messages() -> List[Dict[str, Any]]:
  con = connect()
  try:
    cur = con.execute("SELECT * FROM messages ORDER BY COALESCE(email_timestamp, ts) DESC")
    out = []
    for r in cur.fetchall():
      d = dict(r)
      d["features"] = json.loads(r["features_json"])
      d["reasons"] = json.loads(r["reasons_json"])
      out.append(d)
    return out
  finally:
    con.close()

def get_message(mid: str) -> Optional[Dict[str, Any]]:
  con = connect()
  try:
    cur = con.execute("SELECT * FROM messages WHERE id=?", (mid,))
    r = cur.fetchone()
    if not r: return None
    d = dict(r)
    d["features"] = json.loads(r["features_json"])
    d["reasons"] = json.loads(r["reasons_json"])
    return d
  finally:
    con.close()

def add_feedback(mid: str, label: int):
  con = connect()
  with con:
    con.execute("INSERT INTO feedback(message_id,label,ts) VALUES(?,?,?)",
                (mid, label, int(time.time())))

def save_trace(event: str, payload: Dict[str, Any]):
  con = connect()
  with con:
    con.execute("INSERT INTO traces(ts,event,payload_json) VALUES(?,?,?)",
                (int(time.time()), event, json.dumps(payload, ensure_ascii=False)))
  con.close()

def get_traces(limit: int = 60) -> List[Dict[str, Any]]:
  con = connect()
  try:
    cur = con.execute("SELECT ts,event,payload_json FROM traces ORDER BY id DESC LIMIT ?",
                      (limit,))
    out = []
    for r in cur.fetchall():
      row = {"ts": r["ts"], "event": r["event"]}
      row.update(json.loads(r["payload_json"]))
      out.append(row)
    return out
  finally:
    con.close()

def update_message_score(mid: str, prob: float, label: int, reasons: List[str]):
  con = connect()
  with con:
    con.execute("""
      UPDATE messages SET prob=?, label=?, reasons_json=? WHERE id=?
    """, (float(prob), int(label), json.dumps(reasons), mid))
  con.close()

def delete_message(mid: str):
  """Delete a message by id. Cascades to feedback via FK."""
  con = connect()
  with con:
    con.execute("DELETE FROM messages WHERE id=?", (mid,))
  con.close()
