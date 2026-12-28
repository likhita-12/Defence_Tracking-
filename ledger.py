"""SHA-256 hash-chained ledger.

This is an append-only hash chain in this application's database, not a
distributed blockchain. The latest hash is also stored in ledger_head so a
removed or rewritten block can be detected.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.app.db import Database


def payload_hash(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def block_hash(index: int, timestamp: str, event_type: str, person_id: str, phash: str, previous: str) -> str:
    raw = f"{index}|{timestamp}|{event_type}|{person_id}|{phash}|{previous}".encode()
    return hashlib.sha256(raw).hexdigest()


class Ledger:
    def __init__(self, db: Database):
        self.db = db

    def append(self, event_type: str, person_id: str, payload: dict) -> dict:
        with self.db.lock:
            conn = self.db.conn
            row = conn.execute("select idx, hash from ledger_blocks order by idx desc limit 1").fetchone()
            index = 0 if row is None else int(row["idx"]) + 1
            previous = "0" * 64 if row is None else row["hash"]
            timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
            phash = payload_hash(payload)
            digest = block_hash(index, timestamp, event_type, person_id or "", phash, previous)
            conn.execute(
                """insert into ledger_blocks
                   (idx, timestamp, event_type, person_id, payload_json, payload_hash, previous_hash, hash)
                   values (?, ?, ?, ?, ?, ?, ?, ?)""",
                (index, timestamp, event_type, person_id or "", json.dumps(payload, sort_keys=True), phash, previous, digest),
            )
            conn.execute(
                "insert into ledger_head (id, hash) values (1, ?) on conflict(id) do update set hash=excluded.hash",
                (digest,),
            )
            conn.commit()
            return {"index": index, "hash": digest}

    def list_blocks(self) -> list[dict]:
        with self.db.lock:
            rows = self.db.conn.execute(
                "select idx, timestamp, event_type, person_id, payload_hash, previous_hash, hash from ledger_blocks order by idx"
            ).fetchall()
        return [dict(row) for row in rows]

    def verify(self) -> dict:
        with self.db.lock:
            rows = self.db.conn.execute(
                """select idx, timestamp, event_type, person_id, payload_hash, previous_hash, hash
                   from ledger_blocks order by idx"""
            ).fetchall()
            head = self.db.conn.execute("select hash from ledger_head where id=1").fetchone()
        if not rows:
            return {"ok": False, "reason": "no blocks stored"}
        previous = "0" * 64
        for expected, row in enumerate(rows):
            if int(row["idx"]) != expected:
                return {"ok": False, "reason": f"missing or reordered block at index {expected}"}
            if row["previous_hash"] != previous:
                return {"ok": False, "reason": f"previous hash mismatch at index {expected}"}
            digest = block_hash(
                int(row["idx"]),
                row["timestamp"],
                row["event_type"],
                row["person_id"] or "",
                row["payload_hash"],
                row["previous_hash"],
            )
            if digest != row["hash"]:
                return {"ok": False, "reason": f"block hash mismatch at index {expected}"}
            previous = row["hash"]
        if head is None or head["hash"] != rows[-1]["hash"]:
            return {"ok": False, "reason": "stored head does not match the last block"}
        return {"ok": True, "blocks": len(rows), "head": rows[-1]["hash"]}
