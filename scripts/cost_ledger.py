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
        money(cap)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT budget FROM runs WHERE id=?",(run,)).fetchone()
            if row is None: raise ValueError("unknown run")
            calls=self.db.execute("SELECT cap,actual FROM calls WHERE run=?",(run,)).fetchall()
            if any(actual is not None and F(actual)>F(previous_cap) for previous_cap,actual in calls):
                raise RuntimeError("prior cap violation; run permanently blocked")
            if any(actual is None for _,actual in calls):
                raise RuntimeError("unsettled spend; reconciliation required")
            if sum((F(actual) for _,actual in calls),F(0))+cap>F(row[0]):
                raise RuntimeError("budget exhausted")
            self.db.execute("INSERT INTO calls VALUES (?,?,?,?,NULL)",(run,seq,kind,str(cap)))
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
