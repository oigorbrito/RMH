import sqlite3
import tempfile
from contextlib import closing
import unittest
from pathlib import Path
from fractions import Fraction as F
from scripts.cost_ledger import Ledger
from scripts.candidate_runtime import Config,Outcome,Action,run_task

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"cost.db"
        self.l=Ledger(self.path)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.l.close)
    def test_runtime_persistence(self):
        r=run_task("t","r",Config("m","h"),lambda *a:Outcome("x",F(1),"completed"),
                   lambda *a:(Action("retry",Config("m","h")),F(1,10)),
                   F(5),F(2),2,F(1,10),self.l)
        # sqlite3's connection context manager commits/rolls back but does not close it.
        # Close explicitly so TemporaryDirectory cleanup works on Windows too.
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM calls").fetchone()[0],3)
        other=Ledger(self.path)
        try: self.assertEqual(other.totals("r"),(r.spent,F(0),0))
        finally: other.close()
    def test_unknown_spend_blocks(self):
        def fail(*args): raise TimeoutError("unknown")
        with self.assertRaises(TimeoutError):
            run_task("t","r",Config("m","h"),fail,None,F(4),F(2),ledger=self.l)
        other=Ledger(self.path)
        try:
            self.assertEqual(other.totals("r"),(F(0),F(2),1))
            with self.assertRaises(RuntimeError): other.reserve("r",2,"runner",F(1))
            with self.assertRaises(sqlite3.IntegrityError): other.start("r",F(4))
        finally: other.close()
    def test_overrun_recorded(self):
        self.l.start("r",F(3))
        self.l.reserve("r",0,"runner",F(2))
        with self.assertRaises(RuntimeError): self.l.settle("r",0,F(4))
        self.assertEqual(self.l.totals("r"),(F(4),F(0),0))
        with self.assertRaises(RuntimeError): self.l.reserve("r",1,"runner",F(0))
    def test_overrun_blocks_even_with_remaining_budget_after_reopen(self):
        self.l.start("overrun",F(100))
        self.l.reserve("overrun",0,"runner",F(1))
        with self.assertRaises(RuntimeError):
            self.l.settle("overrun",0,F(2))
        other=Ledger(self.path)
        try:
            self.assertEqual(other.totals("overrun"),(F(2),F(0),0))
            with self.assertRaisesRegex(RuntimeError,"prior cap violation"):
                other.reserve("overrun",1,"runner",F(1))
        finally: other.close()

    def test_duplicate_and_budget(self):
        self.l.start("r",F(2))
        self.l.reserve("r",0,"runner",F(2))
        self.l.settle("r",0,F(1))
        with self.assertRaises(sqlite3.IntegrityError): self.l.reserve("r",0,"runner",F(1))
        with self.assertRaises(RuntimeError): self.l.reserve("r",1,"runner",F(2))
