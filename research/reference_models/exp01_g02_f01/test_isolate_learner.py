"""Contract tests for the fixed, non-exploring G02-F01 isolation probe."""
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock
import isolate_learner as g

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.data=g.pinned_sources()
        self.r=g.load_r01(self.data)

    def test_pins_match_exact_sources(self):
        self.assertEqual(len(self.data),3)
        for path,b in self.data.items():
            self.assertEqual(hashlib.sha256(b).hexdigest(),g.PINNED[path])

    def test_changed_prior_source_denied(self):
        with tempfile.TemporaryDirectory() as work:
            p=Path(work)/"fake.py"
            p.write_bytes(b"synthetic changed bytes")
            with patch.object(g,"PINNED",{p:"0"*64}),self.assertRaises(g.Hold):
                g.pinned_sources()

    def test_cli_only_fixed_development_probe(self):
        for args in ([],["--pilot"],["--verify-development-only","--path","/tmp/other"]):
            with self.subTest(args=args),patch.object(g.sys,"argv",["isolate_learner.py",*args]),patch.object(g,"verify") as verify,patch("sys.stderr",new=io.StringIO()):
                self.assertEqual(g.main(),2)
                verify.assert_not_called()

    def test_explicit_development_mode(self):
        with patch.object(g.sys,"argv",["isolate_learner.py","--verify-development-only"]),patch.object(g,"verify") as verify:
            self.assertEqual(g.main(),0)
            verify.assert_called_once_with()

    def test_error_no_fallback(self):
        with patch.object(g.sys,"argv",["isolate_learner.py","--verify-development-only"]),patch.object(g,"verify",side_effect=g.Hold("synthetic")),patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(g.main(),2)

    def test_release_callback_not_used(self):
        cb=Mock()
        with self.assertRaises(g.Hold):
            g.launch(authorized=True,callback=cb)
        cb.assert_not_called()

    def test_original_command_retained(self):
        cmd=self.r.command(Path("/temporary/staged"),7,["synthetic"]*7,Path("/temporary/canary"))
        self.assertEqual(cmd[:6],[self.r.UNSHARE,"--user","--map-root-user","--net","--",self.r.BWRAP])
        self.assertEqual(cmd.count("--ro-bind"),1)
        self.assertNotIn("--bind",cmd)
        self.assertNotIn("--not-a-security-boundary",cmd)
        self.assertEqual(cmd[cmd.index("--seccomp")+1:],
                         ["7","--","/runtime/bin/python3.12","-I","-S","-B","/probe.py",*(["synthetic"]*7),"/temporary/canary"])
        for flag in ("--unshare-pid","--unshare-cgroup","--assert-userns-disabled","--die-with-parent","--as-pid-1"):
            self.assertIn(flag,cmd)

    def make_prefix(self,base):
        prefix=base/"runtime"
        base_files=("bin/python3.12","lib/python3.12/os.py","lib/python3.12/encodings/__init__.py",
                    "lib/python3.12/encodings/utf_8.py",
                    "lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so")
        files=list(base_files)+["lib/python3.12/"+x for x in g.EXTRA_PY]
        files+=["lib/python3.12/lib-dynload/"+x+".cpython-312-x86_64-linux-gnu.so" for x in g.EXTRA_EXT]
        files+=["lib/python3.12/subprocess.py","lib/python3.12/sqlite3/__init__.py","lib/python3.12/ctypes/__init__.py"]
        for name in files:
            p=prefix/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(("synthetic "+name).encode("ascii"))
        return prefix

    def test_staged_exact_sources_no_broad_runtime_or_journal(self):
        with tempfile.TemporaryDirectory() as work:
            base=Path(work);prefix=self.make_prefix(base)
            root=base/"root";root.mkdir()
            pairs=g.runtime_sources(self.r,prefix)
            with patch.object(self.r,"dependencies") as deps:
                expected=g.stage(self.r,root,pairs,self.data,b"synthetic probe")
            self.assertEqual(expected,self.r.source_inventory(pairs))
            self.assertEqual(len(deps.call_args_list),2+len(g.EXTRA_EXT))
            self.assertEqual((root/"learner.py").read_bytes(),self.data[g.F03/"learner.py"])
            self.assertEqual((root/"r01_probe.py").read_bytes(),self.data[g.R01/"probe.py"])
            self.assertEqual((root/"probe.py").read_bytes(),b"synthetic probe")
            for absent in ("runtime/lib/python3.12/subprocess.py","runtime/lib/python3.12/sqlite3",
                           "runtime/lib/python3.12/ctypes","journal.sqlite3","controller.py","home"):
                self.assertFalse((root/absent).exists())

    def test_missing_extension_stops(self):
        with tempfile.TemporaryDirectory() as work:
            prefix=self.make_prefix(Path(work))
            (prefix/"lib/python3.12/lib-dynload/_decimal.cpython-312-x86_64-linux-gnu.so").unlink()
            with self.assertRaises(OSError):
                g.runtime_sources(self.r,prefix)

    def test_escaped_runtime_file_stops(self):
        with tempfile.TemporaryDirectory() as work:
            base=Path(work);prefix=self.make_prefix(base)
            p=prefix/"lib/python3.12/fractions.py";p.unlink()
            outside=base/"outside";outside.write_bytes(b"synthetic")
            p.symlink_to(outside)
            with self.assertRaises(g.Hold):
                g.runtime_sources(self.r,prefix)

    def report(self):
        return "\n".join(["PASS "+m for m in sorted(self.r.MARKERS)]+["F01 SYNTHETIC PROBE COMPLETE"]+
                         ["PASS "+m for m in sorted(g.MARKERS)]+["G02-F01 SYNTHETIC LEARNER PROBE COMPLETE"])+"\n"

    def test_complete_report(self):
        g.validate(self.r,0,self.report(),"")

    def test_nonzero_or_stderr_not_overridden(self):
        for code,err in ((1,""),(0,"unexpected")):
            with self.subTest(code=code,err=err),self.assertRaises(g.Hold):
                g.validate(self.r,code,self.report(),err)

    def test_incomplete_duplicate_or_extra_evidence_denied(self):
        lines=self.report().splitlines()
        for bad in ("\n".join(lines[1:]),"\n".join(lines[:-2]+lines[-1:]),
                    "\n".join(lines+[lines[-1]]),"\n".join(lines[:1]+lines)):
            with self.subTest(bad=bad[:40]),self.assertRaises((g.Hold,self.r.Hold)):
                g.validate(self.r,0,bad,"")

    def test_worker_direct_outside_sandbox_refuses(self):
        p=subprocess.run([sys.executable,"-B",str(g.BASE/"worker_probe.py")],capture_output=True,timeout=5)
        self.assertEqual(p.returncode,2)
        self.assertIn(b"EXP-G03 NOT AUTHORIZED",p.stderr)

if __name__=="__main__":
    unittest.main()
