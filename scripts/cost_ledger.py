"""Durable per-run reservation journal. SQLite, exact rational money.
Pending reservations block re-entry after unknown spend; no automatic reconciliation.
"""
import sqlite3
from fractions import Fraction as F

from scripts.policy_eval import money


class Ledger:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, budget TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS calls(run TEXT NOT NULL, seq INTEGER NOT NULL,
          kind TEXT NOT NULL, cap TEXT NOT NULL, actual TEXT,
          PRIMARY KEY(run,seq), FOREIGN KEY(run) REFERENCES runs(id));
        CREATE TABLE IF NOT EXISTS violations(run TEXT NOT NULL, seq INTEGER NOT NULL,
          kind TEXT NOT NULL, cap TEXT NOT NULL, actual TEXT NOT NULL,
          PRIMARY KEY(run,seq), FOREIGN KEY(run) REFERENCES runs(id));
        """)
        self.db.execute("PRAGMA foreign_keys=ON")
    def close(self):
        self.db.close()
    def start(self,run,budget):
        money(budget)
        if not isinstance(run,str) or not run.strip():
            raise ValueError("explicit run id")
        with self.db:
            self.db.execute("INSERT INTO runs VALUES (?,?)",(run,str(budget)))
    def reserve(self,run,seq,kind,cap):
        self.reserve_many(run,[(seq,kind,cap)])
    def reserve_many(self,run,reservations):
        rows=list(reservations)
        if not rows or len({seq for seq,_,_ in rows})!=len(rows):
            raise ValueError("distinct reservations required")
        for _,_,cap in rows:
            money(cap)
        if any(not isinstance(kind,str) or not kind for _,kind,_ in rows):
            raise ValueError("reservation kind required")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT budget FROM runs WHERE id=?",(run,)).fetchone()
            if row is None:
                raise ValueError("unknown run")
            if self.db.execute("SELECT 1 FROM violations WHERE run=? LIMIT 1",(run,)).fetchone():
                raise RuntimeError("prior cap violation; run permanently blocked")
            calls=self.db.execute("SELECT cap,actual FROM calls WHERE run=?",(run,)).fetchall()
            if any(actual is not None and F(actual)>F(previous_cap) for previous_cap,actual in calls):
                raise RuntimeError("prior cap violation; run permanently blocked")
            if any(actual is None for _,actual in calls):
                raise RuntimeError("unsettled spend; reconciliation required")
            total_reserved=sum((F(cap) for _,_,cap in rows),F(0))
            total_spent=sum((F(actual) for _,actual in calls),F(0))
            if total_spent+total_reserved>F(row[0]):
                raise RuntimeError("budget exhausted")
            self.db.executemany("INSERT INTO calls VALUES (?,?,?,?,NULL)",
                [(run,seq,kind,str(cap)) for seq,kind,cap in rows])
    def record_violation(self,run,seq,kind,cap,actual):
        if not isinstance(kind,str) or not kind or not isinstance(cap,str) or not isinstance(actual,str):
            raise ValueError("invalid recorded limit violation")
        with self.db:
            if self.db.execute("SELECT 1 FROM calls WHERE run=? AND seq=?",(run,seq)).fetchone() is None:
                raise RuntimeError("limit violation has no reservation")
            self.db.execute("INSERT INTO violations VALUES (?,?,?,?,?)",(run,seq,kind,cap,actual))
    def violations(self,run):
        return self.db.execute(
            "SELECT seq,kind,cap,actual FROM violations WHERE run=? ORDER BY seq",(run,)
        ).fetchall()
    def settle(self,run,seq,actual):
        money(actual)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT cap,actual FROM calls WHERE run=? AND seq=?",(run,seq)).fetchone()
            if row is None or row[1] is not None:
                raise RuntimeError("invalid settlement")
            # Record observed overrun rather than erase billing evidence.
            self.db.execute("UPDATE calls SET actual=? WHERE run=? AND seq=?",(str(actual),run,seq))
        if actual>F(row[0]):
            raise RuntimeError("cap violation; actual cost recorded")
    def totals(self,run):
        rows=self.db.execute("SELECT cap,actual FROM calls WHERE run=?",(run,)).fetchall()
        return (sum((F(a) for _,a in rows if a is not None),F(0)),
                sum((F(c) for c,a in rows if a is None),F(0)),
                sum(a is None for _,a in rows))
