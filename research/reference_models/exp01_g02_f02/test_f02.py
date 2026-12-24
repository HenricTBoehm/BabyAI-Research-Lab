"""Fixed protocol and real anonymous-pipe fault fixtures; no exploration."""
import copy
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch, Mock
import protocol as p
import controller as c

SESSION="a"*64
REQ=p.request(SESSION)
RESULT=p.response(REQ,p.expected_proposal())
class ProtocolTests(unittest.TestCase):
    def test_exact_request(self):
        self.assertEqual(p.parse_request(p.encode(REQ)),REQ)
    def test_invalid_requests(self):
        for changes in ({"seq":True},{"seq":2},{"session":"x"*64},{"kind":"COMMIT"},
                        {"scope":"PILOT"},{"extra":1},{"session":[]},{"seq":1.0}):
            with self.subTest(changes=changes),self.assertRaises(p.Hold):
                p.parse_request(p.encode({**REQ,**changes}))
    def test_malformed_noncanonical(self):
        for raw in (b"",b"{} ",b"{}\r\n",b"[]\n",b'{"x":1,"x":1}\n',
                    b'{"a":NaN}\n',b"\xff\n",b" "*2049+b"\n",b"{\n}\n"):
            with self.subTest(raw=raw[:30]),self.assertRaises(p.Hold): p.decode(raw)
    def test_exact_response(self):
        p.verify_response(p.encode(RESULT),REQ)
    def test_response_binding_and_schema(self):
        for changes in ({"session":"b"*64},{"seq":2},{"seq":True},{"request_sha256":"0"*64},
                        {"steps":1},{"steps":False},{"kind":"EXECUTE"},{"extra":1}):
            with self.subTest(changes=changes),self.assertRaises(p.Hold):
                p.verify_response(p.encode({**RESULT,**changes}),REQ)
    def test_proposal_mutations(self):
        for key,val in (("action","explore"),("model_hash","0"*64),("prediction",[[1,1]]*3),
                        ("visits",[True,0,0])):
            with self.subTest(key=key),self.assertRaises(p.Hold):
                p.response(REQ,{**p.expected_proposal(),key:val})
    def test_frame_size_bound(self):
        with self.assertRaises(p.Hold): p.encode({"x":"x"*2048})

class FakeReport:
    MARKERS={"a","b"}
    @staticmethod
    def validate_report(code,stdout):
        if code!=0 or stdout!="PASS a\nPASS b\nF01 SYNTHETIC PROBE COMPLETE\n":
            raise c.Hold("bad readiness")
PRE=b"PASS a\nPASS b\nF01 SYNTHETIC PROBE COMPLETE\n"
FULL=PRE+c.READY
# Fixed subprocess scripts are synthetic test doubles for the transport alone.
class PipeTests(unittest.TestCase):
    def run_child(self,script,timeout=2):
        proc=subprocess.Popen([sys.executable,"-I","-S","-B","-c",script],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            start_new_session=True,bufsize=0)
        try:
            return c.exchange(proc,p,FakeReport,SESSION,timeout)
        finally:
            c.cleanup(proc)
            self.assertIsNotNone(proc.poll())
            self.assertTrue(all(f.closed for f in (proc.stdin,proc.stdout,proc.stderr)))
    def scripted(self,after,before=FULL):
        return ("import os,sys,time\n"
                f"os.write(1,{before!r})\n"
                "data=sys.stdin.buffer.read()\n"
                f"assert data=={p.encode(REQ)!r}\n"+after)
    def reject(self,script,timeout=2):
        with self.assertRaises((c.Hold,p.Hold,subprocess.TimeoutExpired,OSError)):
            self.run_child(script,timeout)
    def test_real_pipe_round_trip(self):
        a,b=self.run_child(self.scripted(f"os.write(1,{p.encode(RESULT)!r})"))
        self.assertEqual("".join(a),PRE.decode())
        self.assertEqual(b,p.digest(REQ))
    def test_fragmented_response(self):
        raw=p.encode(RESULT)
        self.run_child(self.scripted(f"os.write(1,{raw[:30]!r}); time.sleep(.01); os.write(1,{raw[30:]!r})"))
    def test_missing_readiness(self):
        self.reject("import os; os.write(1,b'G02-F02 READY\\n')")
    def test_premature_response(self):
        self.reject(f"import os; os.write(1,{FULL+p.encode(RESULT)!r})")
    def test_wrong_session(self):
        raw=p.encode({**RESULT,"session":"b"*64})
        self.reject(self.scripted(f"os.write(1,{raw!r})"))
    def test_duplicate_response(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)*2!r})"))
    def test_trailing_byte(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)+b'x'!r})"))
    def test_truncated_response(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)[:-1]!r})"))
    def test_stderr_after_valid_reply(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)!r}); os.write(2,b'bad')"))
    def test_nonzero_after_valid_reply(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)!r}); sys.exit(7)"))
    def test_oversized_unterminated_line(self):
        self.reject(self.scripted("os.write(1,b'x'*4096)"))
    def test_missing_reply(self):
        self.reject(self.scripted("pass"))
    def test_timeout_before_ready(self):
        self.reject("import time; time.sleep(10)",.15)
    def test_timeout_after_ready(self):
        self.reject(self.scripted("time.sleep(10)"),.15)
    def test_timeout_after_result(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)!r}); time.sleep(10)"),.15)
    def test_exit_timeout_after_pipe_eof(self):
        self.reject(self.scripted(f"os.write(1,{p.encode(RESULT)!r}); os.close(1); os.close(2); time.sleep(10)"),.15)

class ContractTests(unittest.TestCase):
    def test_pins(self):
        data=c.pinned()
        self.assertEqual(len(data),3)
        self.assertIn(hashlib.sha256(data[c.BASE/"protocol.py"]).hexdigest(),
                      data[c.BASE/"worker.py"].decode())
    def test_launch_refusal(self):
        cb=Mock()
        with self.assertRaises(c.Hold): c.launch(authorized=True,callback=cb)
        cb.assert_not_called()
    def test_cli_no_fallback(self):
        with patch.object(c.sys,"argv",["controller.py","--verify-development-only"]),patch.object(c,"verify",side_effect=c.Hold("fault")) as v,patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(c.main(),2); v.assert_called_once_with()
    def test_other_cli_refused(self):
        for args in ([],["--pilot"],["--verify-development-only","--other"]):
            with patch.object(c.sys,"argv",["controller.py",*args]),patch.object(c,"verify") as v,patch("sys.stderr",new=io.StringIO()):
                self.assertEqual(c.main(),2); v.assert_not_called()
    def test_worker_direct_refused(self):
        self.assertEqual(subprocess.run([sys.executable,"-I","-S","-B",str(c.BASE/"worker.py")],
                                       capture_output=True,timeout=2).returncode,2)

if __name__=="__main__": unittest.main()
