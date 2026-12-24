from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch

from babyai.eca01_custody import WitnessStore
from babyai.experience import ExperienceStore


class SQLiteLifecycleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "store.sqlite"

    def assert_closed(self, conn):
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed database"):
            conn.execute("SELECT 1")

    def test_witness_closes_after_successful_head_request(self):
        store = WitnessStore(self.path, create=True)
        request = {"op": "head", "stream": "development", "store_id": store.store_id}
        with closing(sqlite3.connect(self.path)) as conn:
            with patch.object(sqlite3, "connect", return_value=conn):
                self.assertIsNone(store.request(request))
            self.assert_closed(conn)

    def test_witness_closes_when_sqlite_denies_setup_pragma(self):
        store = WitnessStore(self.path, create=True)
        before = self.path.read_bytes()
        request = {"op": "head", "stream": "development", "store_id": store.store_id}

        def authorize(action, name, *_):
            if action == sqlite3.SQLITE_PRAGMA and name == "synchronous":
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        with closing(sqlite3.connect(self.path)) as conn:
            conn.set_authorizer(authorize)
            with patch.object(sqlite3, "connect", return_value=conn):
                with self.assertRaises(sqlite3.DatabaseError) as raised:
                    store.request(request)
            self.assertEqual(raised.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
            self.assert_closed(conn)
        self.assertEqual(self.path.read_bytes(), before)

    def test_witness_closes_and_propagates_setup_interrupt(self):
        store = WitnessStore(self.path, create=True)
        self.assert_setup_interrupt_closes(lambda: WitnessStore(store.path))

    def test_experience_closes_and_propagates_setup_interrupt(self):
        self.assert_setup_interrupt_closes(lambda: ExperienceStore(self.path, {"development": True}))

    def assert_setup_interrupt_closes(self, open_store):
        interrupt = KeyboardInterrupt("interrupted during setup")
        with closing(sqlite3.connect(self.path)) as conn:
            interrupted = Mock(wraps=conn)
            interrupted.execute.side_effect = interrupt
            with patch.object(sqlite3, "connect", return_value=interrupted):
                with self.assertRaises(KeyboardInterrupt) as raised:
                    open_store()
            self.assertIs(raised.exception, interrupt)
            interrupted.execute.assert_called_once_with("PRAGMA synchronous=FULL")
            self.assert_closed(conn)
