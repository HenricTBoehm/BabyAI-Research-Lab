import errno
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from babyai.eca01.journal import digest,IntegrityError
from babyai.eca01_custody import WitnessStore
from babyai.eca01_custody_preflight import (
    SCHEMA,custodian_report,operator_report,open_denied
)


class PreflightTests(unittest.TestCase):
    def test_same_uid_missing_socket_fails_no_store_mutation(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"witness.sqlite"
            WitnessStore(path,create=True)
            before=path.read_bytes()
            report=custodian_report(path,Path(temp)/"missing.sock",os.geteuid())
            self.assertFalse(report["attestation"]["precheck_pass"])
            self.assertFalse(report["attestation"]["checks"]["distinct_nonroot_roles"])
            self.assertEqual(path.read_bytes(),before)
            result=operator_report(report,report["sha256"],"qualification:test")
            self.assertEqual(result["disposition"],"HOLD")

    def test_tampered_attestation_rejected(self):
        a={"schema":SCHEMA,"custodian_uid":1001,"operator_uid":1002,"precheck_pass":True}
        envelope={"attestation":a,"sha256":digest(a)}
        with self.assertRaises(IntegrityError):
            operator_report(envelope,"0"*64,"qualification:bad")
        envelope["attestation"]["operator_uid"]=7
        with self.assertRaises(IntegrityError):
            operator_report(envelope,envelope["sha256"],"qualification:bad")

    def test_same_uid_never_probes(self):
        a={"schema":SCHEMA,"custodian_uid":os.geteuid(),"operator_uid":os.geteuid(),"precheck_pass":True}
        envelope={"attestation":a,"sha256":digest(a)}
        with patch("babyai.eca01_custody_preflight.open_denied") as probe:
            result=operator_report(envelope,envelope["sha256"],"qualification:bad")
            probe.assert_not_called()
        self.assertFalse(result["precheck_pass"])

    def test_non_mutating_open_denial_only_permission_errors(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"data"
            path.write_bytes(b"untouched")
            self.assertFalse(open_denied(path,os.O_WRONLY))
            self.assertEqual(path.read_bytes(),b"untouched")
            self.assertFalse(open_denied(Path(temp)/"missing",os.O_RDONLY))
        with patch("os.open",side_effect=PermissionError(errno.EACCES,"denied")):
            self.assertTrue(open_denied("sacrificial",os.O_WRONLY))
