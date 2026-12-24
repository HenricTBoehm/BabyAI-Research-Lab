import errno
from hashlib import sha256
import os
from pathlib import Path
import resource
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(os.environ['R04_REPO'])
BEFORE = Path(__file__).parent/'before'
MODELS = ROOT/'research/reference_models'
sys.path.insert(0, str(MODELS/'exp01_g02_f05_r02_f01_r01'))
import start_diagnostic as start

OLD_HASH = '891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5'
NEW_HASH = '9488e33a46a29e39a092c0bc5c23925885f508cab3c874f272da6706baf8cab4'
OLD_SOURCE = (BEFORE/start.OLD.relative_to(ROOT)).read_bytes()
old = types.ModuleType('r02_historical')
old.__file__ = str(start.OLD)
exec(compile(OLD_SOURCE, old.__file__, 'exec'), old.__dict__)
current, diagnostics = start.load()
h = current.Harness()


class StaticContracts(unittest.TestCase):
    def test_exact_source_delta_and_pins(self):
        check = b'''    # The inner Bubblewrap bootstrap needs a directory on the outer root.
    bootstrap = Path("/tmp")
    mode = bootstrap.lstat().st_mode
    require("/tmp" not in mounts and stat.S_ISDIR(mode) and stat.S_IMODE(mode) == 0o555
            and not any(bootstrap.iterdir()), "outer /tmp bootstrap directory")
'''
        changed = start.OLD.read_bytes()
        for addition in (b'import stat\n', check, b'            "--perms", "0555", "--dir", "/tmp",\n'):
            self.assertEqual(changed.count(addition), 1)
            changed = changed.replace(addition, b'')
        self.assertEqual(changed, OLD_SOURCE)
        pin_file = Path(start.__file__)
        self.assertEqual(pin_file.read_bytes().replace(NEW_HASH.encode(), OLD_HASH.encode()),
                         (BEFORE/pin_file.relative_to(ROOT)).read_bytes())
        self.assertEqual(sha256(start.OLD.read_bytes()).hexdigest(), start.PINS[start.OLD])
        self.assertEqual(sha256(OLD_SOURCE).hexdigest(), OLD_HASH)
        self.assertEqual(sha256(start.OLD.read_bytes()).hexdigest(), NEW_HASH)

    def test_argv_and_existing_read_only_and_scratch_order(self):
        addition = ['--perms', '0555', '--dir', '/tmp']
        params = (h, Path('/fixture-stage'), Path('/fixture-evidence'), Path('/fixture-canary'), 11)
        with patch.object(old, 'namespaces', return_value=list('1234567')), \
             patch.object(current, 'namespaces', return_value=list('1234567')):
            pairs = [(old.outer_command(*params, mode, 120), current.outer_command(*params, mode, 120))
                     for mode in ('fault', 'session')]
            pairs.append((start.command(old, *params, 120), start.command(current, *params, 120)))
        for (old_args, old_child), (args, child) in pairs:
            index = old_args.index('--remount-ro')
            self.assertEqual(old_args[index:index+2], ['--remount-ro', '/'])
            self.assertEqual(args, old_args[:index] + addition + old_args[index:])
            self.assertEqual(child, old_child)
            self.assertEqual(args.count('/tmp'), 1)
            self.assertLess(args.index('--tmpfs'), args.index('--dir'))
        inner = h.r.command(Path('/input/learner'), 12, list('1234567'), '/input/canary')
        self.assertNotIn('/tmp', inner)
        marker = inner.index('--size')
        self.assertEqual(inner[marker:marker+11],
                         ['--size', '16777216', '--tmpfs', '/scratch', '--chmod', '1777',
                          '/scratch', '--remount-ro', '/', '--chdir', '/scratch'])

    def test_outer_seccomp_exports_and_resource_limits_unchanged(self):
        outputs = []
        for controller in (old, current):
            with tempfile.TemporaryFile() as output:
                controller.outer_filter(h.r, output.fileno())
                outputs.append(output.read())
        self.assertGreater(len(outputs[0]), 0)
        self.assertEqual(*outputs)
        self.assertEqual((current.DENY, current.WALL, current.FAULT_WALL, current.SCRATCH),
                         (old.DENY, old.WALL, old.FAULT_WALL, old.SCRATCH))
        for module in (old, current):
            with patch.object(resource, 'setrlimit') as set_limit:
                module.limits()
            self.assertEqual([call.args for call in set_limit.call_args_list], [
                (resource.RLIMIT_AS, (536870912, 536870912)),
                (resource.RLIMIT_CPU, (60, 60)),
                (resource.RLIMIT_FSIZE, (65536, 65536)),
                (resource.RLIMIT_CORE, (0, 0)),
            ])

    def test_start_diagnostic_rejects_old_pin_content(self):
        with patch.object(start, 'PINS', {BEFORE/start.OLD.relative_to(ROOT): NEW_HASH}):
            with self.assertRaisesRegex(RuntimeError, 'start diagnostic source pin'):
                start.load()


class DirectoryPreflight(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bootstrap = self.root/'tmp'
        (self.root/'proc/self/fd').mkdir(parents=True)
        (self.root/'proc/1').mkdir()
        for fd in '012':
            (self.root/'proc/self/fd'/fd).symlink_to('/unused')
        (self.root/'evidence').mkdir()
        self.mountinfo = self.root/'proc/self/mountinfo'
        self.write_mounts()
        statuses = dict.fromkeys(('CapInh', 'CapPrm', 'CapEff', 'CapBnd', 'CapAmb'), '0')
        statuses.update(NoNewPrivs='1', Seccomp='2')
        self.harness = Mock()
        self.enterContext(patch.object(current, 'Path', side_effect=lambda path: self.root/str(path).lstrip('/')))
        self.enterContext(patch.object(current, 'EVIDENCE', self.root/'evidence'))
        self.enterContext(patch.object(current, 'status', return_value=statuses))
        self.enterContext(patch.object(current, 'namespaces', return_value=['outer']*7))
        self.enterContext(patch.multiple(os, getpid=lambda: 1, getuid=lambda: 65534,
                                         geteuid=lambda: 65534, getgid=lambda: 65534,
                                         getegid=lambda: 65534))
        self.enterContext(patch.dict(os.environ, {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'PWD': '/scratch'}, clear=True))
        self.enterContext(patch.object(os, 'statvfs', return_value=types.SimpleNamespace(f_blocks=4096, f_frsize=4096)))
        self.enterContext(patch.object(current.socket, 'socket', side_effect=OSError(errno.EPERM, 'fixture')))
        self.enterContext(patch.object(resource, 'getrlimit', side_effect=lambda kind: {
            resource.RLIMIT_AS: (current.RAM,)*2, resource.RLIMIT_CPU: (current.CPU,)*2,
            resource.RLIMIT_FSIZE: (current.FILE,)*2, resource.RLIMIT_CORE: (0, 0),
        }[kind]))

    def write_mounts(self, root_flags='ro', separate_tmp=False):
        mounts = [('/', root_flags, 'tmpfs'), ('/usr', 'ro', 'ext4'), ('/input', 'ro', 'ext4'),
                  ('/proc', 'rw', 'proc'), ('/evidence', 'rw', 'ext4'), ('/scratch', 'rw', 'tmpfs')]
        if separate_tmp:
            mounts.append(('/tmp', 'ro', 'tmpfs'))
        self.mountinfo.write_text(''.join(f'{i} 0 0:1 / {p} {flags} - {fs} none {flags}\n'
                                          for i, (p, flags, fs) in enumerate(mounts, 1)))

    def make_directory(self):
        self.bootstrap.mkdir()
        self.bootstrap.chmod(0o555)
        self.addCleanup(self.bootstrap.chmod, 0o700)

    def check(self):
        current.outer_checks(self.harness, ['host']*7, '/host-canary')

    def test_accepts_real_empty_directory_with_expected_mode(self):
        self.make_directory()
        self.assertTrue(stat.S_ISDIR(self.bootstrap.lstat().st_mode))
        self.assertEqual(stat.S_IMODE(self.bootstrap.lstat().st_mode), 0o555)
        self.assertEqual(list(self.bootstrap.iterdir()), [])
        self.check()
        self.harness.j.private_dir.assert_called_once_with(self.root/'evidence')

    def test_missing_and_lookalike_directory(self):
        (self.root/'tmp-other').mkdir(mode=0o555)
        with self.assertRaises(FileNotFoundError):
            self.check()

    def test_regular_file(self):
        self.bootstrap.touch(mode=0o555)
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_nonempty_directory_with_hidden_entry(self):
        self.bootstrap.mkdir()
        (self.bootstrap/'.contents').touch()
        self.bootstrap.chmod(0o555)
        self.addCleanup(self.bootstrap.chmod, 0o700)
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_wrong_permissions(self):
        self.bootstrap.mkdir(mode=0o755)
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_symlink_to_empty_directory(self):
        target = self.root/'elsewhere'
        target.mkdir(mode=0o555)
        self.bootstrap.symlink_to(target, target_is_directory=True)
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_dangling_symlink(self):
        self.bootstrap.symlink_to('absent')
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_separate_read_only_mount(self):
        self.make_directory()
        self.write_mounts(separate_tmp=True)
        with self.assertRaisesRegex(current.Hold, '/tmp bootstrap directory'):
            self.check()

    def test_writable_root(self):
        self.make_directory()
        self.write_mounts(root_flags='rw')
        with self.assertRaisesRegex(current.Hold, 'outer read-only mounts'):
            self.check()


if __name__ == '__main__':
    unittest.main(verbosity=2)
