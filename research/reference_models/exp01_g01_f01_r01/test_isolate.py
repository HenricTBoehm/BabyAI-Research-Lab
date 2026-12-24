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

class RuntimeSeparationTests(unittest.TestCase):
    def make_prefix(self, base):
        prefix = base / "pinned"
        for name in (
            "bin/python3.12", "lib/python3.12/os.py",
            "lib/python3.12/encodings/__init__.py",
            "lib/python3.12/encodings/utf_8.py",
            "lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so",
            "lib/python3.12/lib-dynload/_ctypes.cpython-312-x86_64-linux-gnu.so",
        ):
            p = prefix / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(("synthetic " + name).encode("ascii"))
        return prefix

    def test_controller_version_mismatch_holds(self):
        with patch.object(i.sys, "version_info", (3, 12, 16)):
            with self.assertRaises(i.Hold):
                i.check_controller()

    def test_controller_non_system_path_holds(self):
        with patch.object(i.sys, "executable", "/tmp/not-debian-python"):
            with self.assertRaises((i.Hold, OSError)):
                i.check_controller()

    def test_controller_requires_isolated_no_site_and_no_bytecode(self):
        with patch.object(i.sys, "flags", Mock(isolated=0, no_site=0)), patch.object(i.sys, "dont_write_bytecode", False):
            with self.assertRaises(i.Hold):
                i.check_controller()

    def test_fixed_prefix_ignores_home_environment(self):
        expected = Path(i.pwd.getpwuid(os.getuid()).pw_dir) / ".local/opt/cpython-3.12.16"
        with patch.dict(os.environ, {"HOME": "/tmp/forged-home"}):
            self.assertEqual(i.pinned_prefix(), expected)

    def test_selection_not_controller_and_no_ctypes(self):
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            prefix = self.make_prefix(base)
            ctypes_path = prefix / "lib/python3.12/lib-dynload/_ctypes.cpython-312-x86_64-linux-gnu.so"
            ctypes_path.unlink() # simulate notebook absence of _ctypes
            pairs = i.runtime_sources(prefix)
            self.assertEqual(len(pairs), 5)
            self.assertEqual(pairs[0][0], prefix / "bin/python3.12")
            self.assertTrue(all(src.is_relative_to(prefix) for src, _ in pairs))
            self.assertTrue(all("ctypes" not in str(dest) for _, dest in pairs))
            root = base / "root"
            root.mkdir()
            with patch.object(i, "dependencies") as deps:
                expected = i.stage(root, pairs)
            self.assertEqual(expected, i.source_inventory(pairs))
            self.assertEqual([x.args[0] for x in deps.call_args_list], [pairs[0][0], pairs[2][0]])
            self.assertEqual((root / "runtime/bin/python3.12").read_bytes(),
                             pairs[0][0].read_bytes())
            self.assertFalse(any("ctypes" in p.name for p in root.rglob("*")))

    def test_probe_module_missing_stops(self):
        with tempfile.TemporaryDirectory() as work:
            prefix = self.make_prefix(Path(work))
            (prefix / "lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so").unlink()
            with self.assertRaises(OSError):
                i.runtime_sources(prefix)

    def test_escaped_probe_source_stops(self):
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            prefix = self.make_prefix(base)
            source = prefix / "bin/python3.12"
            source.unlink()
            outside = base / "outside"
            outside.write_bytes(b"synthetic outside file")
            source.symlink_to(outside)
            with self.assertRaises(i.Hold):
                i.runtime_sources(prefix)

    def test_inventory_changes_visible(self):
        with tempfile.TemporaryDirectory() as work:
            pairs = i.runtime_sources(self.make_prefix(Path(work)))
            first = i.inventory_digest(i.source_inventory(pairs))
            pairs[0][0].write_bytes(b"changed synthetic file")
            second = i.inventory_digest(i.source_inventory(pairs))
            self.assertNotEqual(first, second)

    def test_runtime_evidence_mandatory(self):
        markers = {"PASS " + k for k in i.MARKERS}
        for name in ("probe-cpython-3.12.16", "probe-runtime-prefix", "probe-minimal-import-path"):
            with self.subTest(name=name), self.assertRaises(i.Hold):
                i.validate_report(0, "\n".join(sorted(markers - {"PASS " + name}) +
                                                  ["F01 SYNTHETIC PROBE COMPLETE"]))

    def test_cli_does_not_accept_runtime_override(self):
        with patch.object(i.sys,"argv",["isolate.py","--verify-development-only","--python","/tmp/other"]), patch.object(i,"verify") as verify, patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(i.main(),2)
            verify.assert_not_called()

if __name__ == "__main__":
    unittest.main()
