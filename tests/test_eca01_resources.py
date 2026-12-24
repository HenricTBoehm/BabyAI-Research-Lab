"""PRQ-08 development-only verification; PRQ-09 fixtures are synthetic."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from babyai import eca01_resources as resources, eca01_seed_namespace as seeds
from babyai.eca01_custody import WitnessStore, StdioWitnessClient
from babyai.eca01.journal import IntegrityError
from babyai.eca01_analysis import contract, evaluate
from test_eca01_analysis import report_for, costs_for


class ResourceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        store=WitnessStore(self.root/"witness.sqlite",create=True)
        self.client=StdioWitnessClient([sys.executable,"-m","babyai.eca01_custody","request",
                                       "--store",str(store.path)],store.store_id,os.geteuid())

    def test_mini_end_to_end_and_inventory(self):
        root=self.root/"mini"
        result=resources.qualify(root,"PRQ08-mini",self.client,"test-host")
        self.assertEqual(len(result["runs"]),8)
        self.assertEqual(len(result["observed_start_intents"]),8)
        self.assertIsNone(result["peak_bytes"])
        self.assertIsNone(result["shared_retained_bytes"])
        self.assertEqual(result["disposition"],"development-only-not-operationally-qualified")
        self.assertEqual(json.loads((root/"register-report.json").read_text())["counts"]["completed"],8)
        self.assertEqual(json.loads((root/"resource-inventory.json").read_text()),result)
        for row in result["runs"]:
            key=row["run_id"]
            self.assertEqual(row["archive_bytes"],row["db_bytes"]+row["receipt_bytes"])
            self.assertGreater(sum(row[p+"_seconds"] for p in resources.PHASES),0)
            for path in (root/"archive"/key).iterdir():
                if path.name=="verification.json":
                    proof=json.loads(path.read_text())
                    self.assertEqual(proof["verified_count"],8)
                    self.assertEqual(proof["run_head"],row["run_head"])
                    for name,expected in proof["artifacts"].items():
                        self.assertEqual(resources.legacy._sha(path.parent/name),expected["sha256"])
                else:
                    self.assertEqual(path.read_bytes(),(root/"originals"/path.name).read_bytes())
        self.assertGreaterEqual(result["local_sampled_peak_bytes_lower_bound"],
                                result["local_retained_bytes_before_report"])
        with self.assertRaises(FileExistsError):
            resources.qualify(root,"PRQ08-mini",self.client,"test-host")

    def test_probe_full_design_boundaries_and_namespace(self):
        plan=resources.probe_plan("PRQ08-full",self.client,2000,1)
        self.assertEqual(len(plan["assignments"]),8)
        self.assertEqual(sum(r["target"] for r in plan["assignments"]),16000)
        for r in plan["assignments"]:
            self.assertEqual(r["seed_namespace"],"development-v2")
            self.assertEqual(r["environment_seed"]>>62,1)
            self.assertEqual(r["policy_seed"]>>62,1)
        for target,rep in ((2001,1),(0,1),(8,0),(8,20)):
            with self.assertRaises(IntegrityError):
                resources.probe_plan("PRQ08-invalid",self.client,target,rep)

    def test_short_probe(self):
        result=resources.qualify(self.root/"probe","PRQ08-probe",self.client,
                                 "test-host",mode="probe",target=2)
        self.assertEqual(len(result["runs"]),8)
        self.assertIsNone(result["register_head"])

    def test_gate_and_fail_before_start(self):
        for study, mode in (("pilot","mini"),("PRQ08-test","pilot")):
            with self.assertRaises(IntegrityError):
                resources.qualify(self.root/"absent",study,self.client,"host",mode=mode)
        root=self.root/"fail"
        with self.assertRaisesRegex(IntegrityError,"Free-space"):
            resources.qualify(root,"PRQ08-fail",self.client,"host",min_free_bytes=10**30)
        events=[json.loads(line) for line in (root/"measurement.jsonl").read_text().splitlines()]
        self.assertIn("phase-failure",[e["event"] for e in events])
        self.assertNotIn("cost-row",[e["event"] for e in events])
        self.assertEqual(events[-1]["event"],"qualification-stopped")
        self.assertFalse((root/"resource-inventory.json").exists())

    def test_archive_tamper_no_overwrite(self):
        root=self.root/"source"; root.mkdir()
        a={"db":"data","receipt":"receipt"}
        for k in a.values():
            (root/k).write_bytes(b"abc")
        evidence={"artifacts":{k:{"size":3,"sha256":resources.legacy._sha(root/k)} for k in a.values()}}
        dest=self.root/"archive"
        self.assertEqual(resources.archive_verified(root,dest,a,evidence),6)
        with self.assertRaises(FileExistsError):
            resources.archive_verified(root,dest,a,evidence)
        (root/"data").write_bytes(b"bad")
        with self.assertRaisesRegex(IntegrityError,"Source changed"):
            resources.archive_verified(root,self.root/"other",a,evidence)
        self.assertEqual((dest/"data").read_bytes(),b"abc")

    def test_inventory_rejects_alias(self):
        root=self.root/"files"; root.mkdir()
        (root/"one").write_bytes(b"x")
        (root/"alias").symlink_to(root/"one")
        with self.assertRaises(IntegrityError):
            resources.inventory(root)

    def test_prq09_schema_synthetic_not_empirical(self):
        plan=seeds.make_plan(seeds.PILOT_ID,self.client.store_id,self.client.uid)
        c=contract(plan)
        report=report_for(plan)
        synthetic=costs_for(plan,c,report)
        kwargs=dict(rows=synthetic["runs"],observed_start_order=synthetic["observed_start_order"],
                    host_id="synthetic",shared_seconds=10,shared_bytes=4000,
                    peak_bytes=1000000,peak_evidence="synthetic-only")
        envelope=resources.validated_cost_envelope(plan,c,report,**kwargs)
        self.assertEqual(evaluate(plan,c,report,envelope),evaluate(plan,c,report,synthetic))
        for change in ({"peak_bytes":1},{"peak_evidence":""},{"host_id":""},{"observed_start_order":[]}):
            with self.assertRaises(IntegrityError):
                resources.validated_cost_envelope(plan,c,report,**{**kwargs,**change})
        rows=copy.deepcopy(kwargs["rows"]); rows[0]["db_bytes"]+=1
        with self.assertRaises(IntegrityError):
            resources.validated_cost_envelope(plan,c,report,**{**kwargs,"rows":rows})
        mini=seeds.make_plan("PRQ08-mini",self.client.store_id,self.client.uid,technical=True)
        with self.assertRaises(IntegrityError):
            resources.validated_cost_envelope(mini,c,report,**kwargs)


if __name__=="__main__":
    unittest.main()
