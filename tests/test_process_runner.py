import ctypes
import os
import sys
import tempfile
import time
import unittest
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Action, Config, run_task
from scripts.cost_ledger import Ledger
from scripts.process_runner import ProcessRunner

CHILD = """import json,os,sys
from pathlib import Path
r=json.load(sys.stdin)
assert 'RMH_TEST_SECRET' not in os.environ
if r['previous'] is None:
    assert not Path('marker').exists()
else:
    assert Path('marker').exists()
Path('marker').write_text(r['model'])
print(json.dumps({'artifact':r['model']+':'+r['harness'],'cost':'1/10','status':'running'}))
"""

class ProcessTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.a=Config("m","h")
        self.b=Config("n","i")
        self.cmd=(sys.executable,"-c",CHILD)
        self.ledger=Ledger(self.root/"cost.db")
        self.addCleanup(self.ledger.close)
    def test_external_joint_restart(self):
        runner=ProcessRunner(self.root/"work",{self.a:self.cmd,self.b:self.cmd})
        r=run_task("task","joint",self.a,runner,lambda *a:(Action("joint",self.b),F(0)),
                   F(1),F(1,4),ledger=self.ledger)
        self.assertEqual((r.artifact,r.spent),("n:i",F(1,5)))
        self.assertEqual(self.ledger.totals("joint"),(F(1,5),F(0),0))
        self.assertTrue((self.root/"work/joint_0/marker").exists())
        self.assertTrue((self.root/"work/joint_1/marker").exists())
    def test_continuation(self):
        runner=ProcessRunner(self.root/"work",{self.a:self.cmd})
        r=run_task("task","cont",self.a,runner,lambda *a:(Action("continue",self.a),F(0)),
                   F(1),F(1,4),ledger=self.ledger)
        self.assertEqual(r.spent,F(1,5))
        self.assertEqual(len(list((self.root/"work").iterdir())),1)
    def test_continuation_rejects_mismatched_identity(self):
        runner=ProcessRunner(self.root/"work",{self.a:self.cmd,self.b:self.cmd})
        initial=runner("task","cont:0",self.a,None,F(1))
        for args in [("task",self.a,"wrong"),("different",self.a,initial.artifact),
                     ("task",self.b,initial.artifact)]:
            with self.assertRaises(ValueError):
                runner(args[0],"cont:0",args[1],args[2],F(1))

    def test_timeout_preserves_reservation(self):
        runner=ProcessRunner(self.root/"work",{self.a:(sys.executable,"-c","import time; time.sleep(5)")},.1)
        with self.assertRaises(TimeoutError):
            run_task("task","slow",self.a,runner,None,F(1),F(1,4),ledger=self.ledger)
        self.assertEqual(self.ledger.totals("slow"),(F(0),F(1,4),1))

    @unittest.skipUnless(os.name=="nt","Windows taskkill tree behavior only")
    def test_timeout_kills_descendants_on_windows(self):
        script=("import subprocess,sys,time; "
                "child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); "
                "open('child.pid','w').write(str(child.pid)); time.sleep(30)")
        runner=ProcessRunner(self.root/"work",{self.a:(sys.executable,"-c",script)},.5)
        with self.assertRaises(TimeoutError):
            runner("task","tree:0",self.a,None,F(1,4))
        child_pid=int((self.root/"work/tree_0/child.pid").read_text())
        kernel32=ctypes.WinDLL("kernel32",use_last_error=True)
        kernel32.OpenProcess.argtypes=[ctypes.c_uint32,ctypes.c_int,ctypes.c_uint32]
        kernel32.OpenProcess.restype=ctypes.c_void_p
        kernel32.CloseHandle.argtypes=[ctypes.c_void_p]
        for _ in range(30):
            handle=kernel32.OpenProcess(0x1000,False,child_pid)
            if not handle:
                if ctypes.get_last_error()==87:
                    break
                self.fail(f"could not inspect descendant process: WinError {ctypes.get_last_error()}")
            kernel32.CloseHandle(handle)
            time.sleep(.1)
        else:
            self.fail("descendant process survived timeout cleanup")

    def test_bad_output(self):
        runner=ProcessRunner(self.root/"work",{self.a:(sys.executable,"-c","print('not json')")})
        with self.assertRaises(RuntimeError):
            run_task("task","bad",self.a,runner,None,F(1),F(1,4),ledger=self.ledger)
        self.assertEqual(self.ledger.totals("bad"),(F(0),F(1,4),1))
    def test_unknown_config(self):
        runner=ProcessRunner(self.root/"work",{self.a:self.cmd})
        with self.assertRaises(ValueError): runner("task","unknown:0",self.b,None,F(1))
    def test_environment_not_inherited(self):
        from unittest.mock import patch
        runner=ProcessRunner(self.root/"work",{self.a:self.cmd})
        with patch.dict(os.environ,{"RMH_TEST_SECRET":"not-forwarded"}):
            self.assertEqual(runner("task","env:0",self.a,None,F(1)).cost,F(1,10))
