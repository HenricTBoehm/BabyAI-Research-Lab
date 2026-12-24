"""Run the historical PRQ-10 tests with the code and data they bind."""
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_CHECKOUT = "387b534cdf12efa615c0c6b4f061178d431694ba"

HISTORICAL_TEST_RUNNER = """
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))
suite = unittest.defaultTestLoader.discover("tests", pattern="test_eca01_prq10.py")
if suite.countTestCases() != 6:
    raise SystemExit("Expected all six historical PRQ-10 tests")
result = unittest.TextTestRunner().run(suite)
sys.exit(not result.wasSuccessful() or bool(result.skipped))
"""


class PRQ10Tests(unittest.TestCase):
    def test_historical_hold_and_tamper_checks(self):
        git_env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1"}
        archive = subprocess.check_output(
            ["git", "archive", "--format=zip", HISTORICAL_CHECKOUT],
            cwd=ROOT, env=git_env, timeout=30,
        )
        with tempfile.TemporaryDirectory() as checkout:
            with zipfile.ZipFile(io.BytesIO(archive)) as snapshot:
                snapshot.extractall(checkout)
            # Ignore the parent working tree's PYTHONPATH and import cache.
            command = [sys.executable, "-I", "-S", "-B", "-W", "always::ResourceWarning"]
            if tracemalloc.is_tracing():
                command.extend(["-X", f"tracemalloc={tracemalloc.get_traceback_limit()}"])
            result = subprocess.run(
                [*command, "-c", HISTORICAL_TEST_RUNNER], cwd=checkout, timeout=120,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("ResourceWarning:", result.stdout)


if __name__ == "__main__":
    unittest.main()
