"""PRQ-10 documentary tests: no learner, register, witness or run instantiated."""
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
HISTORICAL_CHECKOUT="387b534cdf12efa615c0c6b4f061178d431694ba"
spec=importlib.util.spec_from_file_location("prq10_verify",ROOT/"research/qualification/eca01_prq10_verify.py")
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PRQ10Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The HOLD verifier binds the historical bytes, not the current revision.
        tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root=Path(tmp.name)
        archive=subprocess.check_output(
            ["git","archive","--format=zip",HISTORICAL_CHECKOUT],cwd=ROOT)
        with zipfile.ZipFile(io.BytesIO(archive)) as snapshot:
            snapshot.extractall(cls.root)

    def setUp(self):
        self.record=json.loads((self.root/audit.REGISTER).read_text())

    def test_exact_baseline_and_hold(self):
        result=audit.verify(self.root,self.record)
        self.assertEqual(result["documentary_verification"],"PASS")
        self.assertEqual(result["decision"],"HOLD-NOT-AUTHORIZED")
        self.assertEqual(result["open_obligations"],31)
        self.assertEqual(result["pilot_interactions_executed_by_verifier"],0)
        self.assertFalse(result["pilot_authorized"])

    def test_reject_authority_or_caps(self):
        for key,value in (("pilot_authorized",True),("owner_release_reference","htb"),
                          ("disposition","GO"),("pilot_orchestrator_qualified",True),
                          ("target_host","invented")):
            r=copy.deepcopy(self.record); r[key]=value
            with self.assertRaises(ValueError): audit.verify(self.root,r)
        r=copy.deepcopy(self.record); r["design"]["resource_caps"]["max_machine_seconds"]=1
        with self.assertRaises(ValueError): audit.verify(self.root,r)

    def test_reject_removed_or_fake_closed_obligation(self):
        r=copy.deepcopy(self.record); r["obligations"].pop()
        with self.assertRaisesRegex(ValueError,"obligation"): audit.verify(self.root,r)
        r=copy.deepcopy(self.record); r["obligations"][0]["status"]="PASS"
        with self.assertRaisesRegex(ValueError,"closure"): audit.verify(self.root,r)
        r=copy.deepcopy(self.record); r["gates"][-1]["status"]="PASS"
        with self.assertRaisesRegex(ValueError,"Gate"): audit.verify(self.root,r)

    def test_reject_cycle_and_missing_dependency_link(self):
        r=copy.deepcopy(self.record)
        by={x["id"]:x for x in r["obligations"]}
        by["OC01"]["depends_on"]=["OC11"]
        with self.assertRaisesRegex(ValueError,"Cyclic"): audit.verify(self.root,r)
        r=copy.deepcopy(self.record)
        by={x["id"]:x for x in r["obligations"]}
        by["REL07"]["depends_on"]=[]
        with self.assertRaisesRegex(ValueError,"snapshot changed"): audit.verify(self.root,r)

    def test_tampered_blob_or_path(self):
        r=copy.deepcopy(self.record); r["baseline_inventory"][0]["git_blob"]="0"*40
        with self.assertRaisesRegex(ValueError,"tree mismatch"): audit.verify(self.root,r)
        r=copy.deepcopy(self.record); r["baseline_inventory"][0]["path"]="../outside"
        with self.assertRaisesRegex(ValueError,"Unsafe path"): audit.verify(self.root,r)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for item in self.record["baseline_inventory"]:
                dest=root/item["path"]; dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes((self.root/item["path"]).read_bytes())
            altered=root/self.record["baseline_inventory"][0]["path"]
            altered.write_bytes(altered.read_bytes()+b"\n")
            with self.assertRaisesRegex(ValueError,"content mismatch"): audit.verify(root,self.record)

    def test_seed_freeze_not_pilot_release(self):
        r=copy.deepcopy(self.record); r["design"]["runs"]=159
        with self.assertRaisesRegex(ValueError,"Design"): audit.verify(self.root,r)
        r=copy.deepcopy(self.record); r["roles"]["custodian"]="fabricated"
        with self.assertRaisesRegex(ValueError,"role"): audit.verify(self.root,r)


if __name__=="__main__":
    unittest.main()
