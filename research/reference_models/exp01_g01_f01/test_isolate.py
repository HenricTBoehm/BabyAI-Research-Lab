"""Structural and negative development tests. No learner or network connection."""
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
import isolate as i

class ContractTests(unittest.TestCase):
    def test_launch_refuses_forged_approval(self):
        callback = Mock()
        with self.assertRaises(i.Hold):
            i.launch(authorized=True, callback=callback)
        callback.assert_not_called()

    def test_cli_refuses_any_other_arguments(self):
        for args in ([], ["--pilot"], ["--verify-development-only", "extra"]):
            with self.subTest(args=args), patch.object(i.sys, "argv", ["isolate.py", *args]), patch.object(i, "verify") as verify, patch("sys.stderr", new=io.StringIO()):
                self.assertEqual(i.main(), 2)
                verify.assert_not_called()

    def test_cli_only_explicit_development_mode(self):
        with patch.object(i.sys, "argv", ["isolate.py", "--verify-development-only"]), patch.object(i, "verify") as verify:
            self.assertEqual(i.main(), 0)
            verify.assert_called_once_with()

    def test_cli_hold_on_failure(self):
        with patch.object(i.sys, "argv", ["isolate.py", "--verify-development-only"]), patch.object(i, "verify", side_effect=i.Hold("synthetic")), patch("sys.stderr", new=io.StringIO()):
            self.assertEqual(i.main(), 2)

    def test_network_layer_mandatory(self):
        cmd = i.command(Path("/temporary/stage"), 8, ["test"]*7, Path("/synthetic-canary"))
        self.assertEqual(cmd[:6], [i.UNSHARE, "--user", "--map-root-user", "--net", "--", i.BWRAP])
        self.assertNotIn("--unshare-user-try", cmd)
        self.assertNotIn("--not-a-security-boundary", cmd)

    def test_fixed_ro_mount_and_child(self):
        cmd = i.command(Path("/temporary/stage"), 8, ["test"]*7, Path("/synthetic-canary"))
        self.assertEqual(cmd.count("--ro-bind"), 1)
        n = cmd.index("--ro-bind")
        self.assertEqual(cmd[n+1:n+3], ["/temporary/stage", "/"])
        self.assertNotIn("--bind", cmd)
        for flag in ("--unshare-pid", "--unshare-ipc", "--unshare-uts", "--unshare-cgroup", "--disable-userns", "--assert-userns-disabled", "--clearenv", "--seccomp", "--die-with-parent", "--as-pid-1"):
            self.assertIn(flag, cmd)
        self.assertEqual(cmd[cmd.index("--seccomp")+1:], ["8", "--", "/runtime/bin/python3.12", "-I", "-S", "-B", "/probe.py", *(["test"]*7), "/synthetic-canary"])

    def test_dangerous_syscalls_not_allowed(self):
        for name in ("socket", "socketpair", "connect", "accept", "fork", "vfork", "clone", "clone3", "unshare", "setns", "mount", "open_by_handle_at", "ptrace", "bpf", "io_uring_setup"):
            self.assertNotIn(name, i.ALLOW)

    def test_bpf_compiled_nonempty(self):
        with tempfile.TemporaryFile() as f:
            i.create_filter(f.fileno())
            data = f.read()
            self.assertGreater(len(data), 0)
            self.assertEqual(len(data) % 8, 0)

    def report(self):
        return "\n".join(["PASS " + k for k in sorted(i.MARKERS)] + ["F01 SYNTHETIC PROBE COMPLETE"]) + "\n"

    def test_complete_report(self):
        i.validate_report(0, self.report())

    def test_exit_failure_not_overridden(self):
        with self.assertRaises(i.Hold):
            i.validate_report(1, self.report())

    def test_incomplete_or_duplicate_evidence(self):
        lines = self.report().splitlines()
        for bad in ("\n".join(lines[1:]), "\n".join([lines[0]] + lines), "", self.report()+"unexpected\n"):
            with self.subTest(bad=bad[:40]), self.assertRaises(i.Hold):
                i.validate_report(0, bad)

    def test_untrusted_tools_denied(self):
        fake = Mock()
        fake.st_uid = 65534
        fake.st_mode = 0o100755
        with patch.object(Path, "stat", return_value=fake), patch.object(Path, "resolve", return_value=Path("/usr/bin/bwrap")):
            with self.assertRaises(i.Hold):
                i.check_tools()

if __name__ == "__main__":
    unittest.main()
