"""REL01 only development seeds, no actual authority or pilot execution."""
import copy
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from babyai import eca01_orchestrator as orch, eca01_seed_namespace as seeds
from babyai.eca01_custody import WitnessStore, state
from babyai.eca01.journal import IntegrityError, digest


class LocalWitness:
    """In-process sacrificial protocol simulator; not independent custody."""
    def __init__(self,path):
        self.store=WitnessStore(path,create=True)
        self.store_id=self.store.store_id
        self.uid=os.geteuid()
        self.calls=[]
        self.reject_archive=False
        self.lose_archive_ack=False

    def head(self,stream):
        self.calls.append(("head",stream))
        return self.store.request({"op":"head","stream":stream,"store_id":self.store_id})

    def enroll(self,stream,nxt):
        self.calls.append(("enroll",stream))
        if self.reject_archive and stream.startswith("rel01-archive:"):
            raise IntegrityError("Simulated archive ACK unavailable")
        result=self.store.request({"op":"enroll","stream":stream,"store_id":self.store_id,"next":nxt})
        if self.lose_archive_ack and stream.startswith("rel01-archive:"):
            raise IntegrityError("Simulated lost ACK after commit")
        return result

    def advance(self,stream,prior,nxt):
        self.calls.append(("advance",stream))
        return self.store.request({"op":"advance","stream":stream,"store_id":self.store_id,
                                   "prior":prior,"next":nxt})


class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.client=LocalWitness(self.root/"witness.sqlite")
        self.plan=seeds.make_plan("REL01-test",self.client.store_id,self.client.uid,technical=True)
        self.limits={"max_machine_seconds":300,"max_retained_bytes":100000000,
                     "max_peak_bytes":200000000,"min_free_bytes":1}
        self.binding=orch.rehearsal_binding(self.plan,self.client,"test-host",self.limits)

    def test_pilot_never_authorized_even_with_fabricated_release(self):
        for release in (None,"htb",{"status":"AUTHORIZED","all_gates":"PASS","signature":"fake"}):
            self.assertFalse(orch.pilot_status(release=release)["execution_enabled"])
            with self.assertRaises(IntegrityError): orch.refuse_pilot(release=release)
        plan=seeds.make_plan(seeds.PILOT_ID,self.client.store_id,self.client.uid)
        with self.assertRaises(IntegrityError):
            orch.rehearse(self.root/"pilot",plan,self.binding,self.client)
        self.assertEqual(self.client.calls,[])
        self.assertFalse((self.root/"pilot").exists())

    def test_binding_and_seed_tamper_no_side_effects(self):
        for key,val in (("pilot_authorized",True),("assignment_order",self.binding["assignment_order"][::-1]),
                        ("plan_sha256","0"*64),("source_sha256",{})):
            b=copy.deepcopy(self.binding); b[key]=val
            with self.assertRaises(IntegrityError): orch.rehearse(self.root/"bad",self.plan,b,self.client)
        p=copy.deepcopy(self.plan)
        p["assignments"][0]["environment_seed"]=seeds.seed("pilot-v2","environment","E0",0)
        with self.assertRaises(IntegrityError): orch.rehearse(self.root/"bad",p,self.binding,self.client)
        self.assertEqual(self.client.calls,[])
        self.assertFalse((self.root/"bad").exists())

    def test_full_mini_sequence_and_bound_evidence(self):
        root=self.root/"run"
        out=orch.rehearse(root,self.plan,self.binding,self.client)
        self.assertEqual(out["verified_development_interactions"],64)
        self.assertEqual(out["observed_successful_start_order"],self.binding["assignment_order"])
        self.assertEqual(out["archive_acknowledgements"],8)
        self.assertFalse(out["pilot_authorized"])
        self.assertIsNone(out["peak_bytes"])
        self.assertEqual(len(out["runs"]),8)
        report=json.loads((root/"rehearsal-report.json").read_text())
        self.assertEqual(out["completion_control_head"],self.client.head("rel01-control:REL01-test")["head"])
        events=self.client.store.audit("rel01-control:REL01-test")
        self.assertEqual(events,self.client.head("rel01-control:REL01-test"))
        with closing(sqlite3.connect((root/"control.sqlite").as_uri()+"?mode=ro",uri=True)) as conn:
            log=[json.loads(row[0]) for row in conn.execute("SELECT payload FROM events ORDER BY step")]
        self.assertEqual([e["run_id"] for e in log if e["event"]=="started"],
                         self.binding["assignment_order"])
        self.assertEqual(log[-1],{"event":"rehearsal-complete","report_sha256":digest(report)})
        for key in self.binding["assignment_order"]:
            positions={e["event"]:i for i,e in enumerate(log) if e.get("run_id")==key
                       and e["event"] in ("started","archive-acknowledged","terminal-verified")}
            self.assertLess(positions["started"],positions["archive-acknowledged"])
            self.assertLess(positions["archive-acknowledged"],positions["terminal-verified"])
            proof=json.loads((root/"archive"/key/"verification.json").read_text())
            self.assertEqual(self.client.head("rel01-archive:"+key),state(digest(proof),0,digest(proof)))
            orch.check_archive(root,proof)
        self.assertEqual(report["precompletion_control_head"],out["precompletion_control_head"])
        self.assertEqual(json.loads((root/"register-report.json").read_text())["counts"]["completed"],8)
        with self.assertRaises(IntegrityError): orch.rehearse(root,self.plan,self.binding,self.client)
        with self.assertRaises(IntegrityError): orch.rehearse(self.root/"new",self.plan,self.binding,self.client)

    def test_archive_ack_failure_blocks_completion_and_next_start(self):
        self.client.reject_archive=True
        root=self.root/"ack-fail"
        with self.assertRaisesRegex(IntegrityError,"ACK unavailable"):
            orch.rehearse(root,self.plan,self.binding,self.client)
        keys=self.binding["assignment_order"]
        self.assertIsNotNone(self.client.head(self.plan["manifests"][keys[0]]["custody"]["stream"]))
        self.assertIsNone(self.client.head(self.plan["manifests"][keys[1]]["custody"]["stream"]))
        self.assertTrue((root/"archive"/keys[0]/"verification.json").exists())
        self.assertFalse((root/"rehearsal-report.json").exists())
        events=[json.loads(line) for line in (root/"measurement.jsonl").read_text().splitlines()]
        self.assertEqual([e["run_id"] for e in events if e["event"]=="started"],keys[:1])
        self.assertEqual(events[-1]["event"],"rehearsal-stopped")
        self.assertNotIn("cost-row",[e["event"] for e in events])

    def test_archive_ack_lost_after_commit_never_retries(self):
        self.client.lose_archive_ack=True
        root=self.root/"lost-ack"
        keys=self.binding["assignment_order"]
        with self.assertRaisesRegex(IntegrityError,"lost ACK"):
            orch.rehearse(root,self.plan,self.binding,self.client)
        self.assertIsNotNone(self.client.head("rel01-archive:"+keys[0]))
        self.assertIsNone(self.client.head(self.plan["manifests"][keys[1]]["custody"]["stream"]))
        self.assertFalse((root/"rehearsal-report.json").exists())
        with self.assertRaises(IntegrityError):
            orch.rehearse(self.root/"retry",self.plan,self.binding,self.client)

    def test_mid_campaign_binding_mutation_halts(self):
        root=self.root/"binding-mutated"
        start=seeds.SeedSeparatedRegister.start
        def mutate(reg,key,artifacts):
            start(reg,key,artifacts)
            path=root/"rehearsal-binding.json"
            changed=json.loads(path.read_text())
            changed["pilot_authorized"]=True
            path.write_text(json.dumps(changed))
        with patch.object(seeds.SeedSeparatedRegister,"start",mutate):
            with self.assertRaisesRegex(IntegrityError,"Bound inputs changed"):
                orch.rehearse(root,self.plan,self.binding,self.client)
        self.assertFalse(any(op=="enroll" and stream.startswith("run:") for op,stream in self.client.calls))
        self.assertFalse((root/"rehearsal-report.json").exists())

    def test_write_failure_preserves_uncertain_assignment(self):
        root=self.root/"write-fail"
        with patch.object(seeds.SeedSeparatedRegister,"run_assignment",side_effect=IntegrityError("write fault")):
            with self.assertRaisesRegex(IntegrityError,"write fault"):
                orch.rehearse(root,self.plan,self.binding,self.client)
        self.assertFalse((root/"rehearsal-report.json").exists())
        self.assertFalse(any(op=="enroll" and stream.startswith("rel01-archive:") for op,stream in self.client.calls))
        self.assertTrue((root/"register.sqlite").exists())

    def test_resource_shortfall_refuses_before_start(self):
        limits=copy.deepcopy(self.limits); limits["min_free_bytes"]=10**30
        b=orch.rehearsal_binding(self.plan,self.client,"test-host",limits)
        with self.assertRaisesRegex(IntegrityError,"Free-space"):
            orch.rehearse(self.root/"low",self.plan,b,self.client)
        self.assertFalse((self.root/"low").exists())
        self.assertFalse(any(op!="head" for op,_ in self.client.calls))

    def test_local_byte_cap_stops_before_enrollment(self):
        limits=copy.deepcopy(self.limits); limits["max_retained_bytes"]=1
        b=orch.rehearsal_binding(self.plan,self.client,"test-host",limits)
        with self.assertRaisesRegex(IntegrityError,"byte cap"):
            orch.rehearse(self.root/"low",self.plan,b,self.client)
        self.assertFalse(any(op!="head" for op,_ in self.client.calls))
        self.assertTrue((self.root/"low"/"measurement.jsonl").exists())

    def test_archive_tamper_refuses_next_start(self):
        original=orch.check_archive
        key=self.binding["assignment_order"][0]
        def tamper(root,proof):
            if (root/"archive"/key/"verification.json").exists() and self.client.head("rel01-archive:"+key):
                artifact=root/"archive"/key/self.plan["assignments"][0]["db"]
                artifact.write_bytes(b"tamper")
            original(root,proof)
        with patch.object(orch,"check_archive",side_effect=tamper):
            with self.assertRaisesRegex(IntegrityError,"Archive bytes changed"):
                orch.rehearse(self.root/"tamper",self.plan,self.binding,self.client)
        self.assertIsNone(self.client.head(self.plan["manifests"][self.binding["assignment_order"][1]]["custody"]["stream"]))


if __name__=="__main__":
    unittest.main()
