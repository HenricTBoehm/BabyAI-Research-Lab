import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import sys
import unittest

from babyai.eca01 import journal
from babyai import eca01_registry as legacy, eca01_hardened as hardened
from babyai.eca01_custody import WitnessStore, StdioWitnessClient
from babyai.eca01_seed_namespace import (
    seed,domain_seeds,check_design,historical_inventory,roster,roster_csv,
    make_plan,validate_plan,SeedSeparatedRegister,DOMAINS,PILOT_ID,DEVELOPMENT_ID
)


class SeedDesignTests(unittest.TestCase):
    def test_domain_separation_and_injective_registered_keys(self):
        d,p=domain_seeds("development-v2"),domain_seeds("pilot-v2")
        self.assertEqual(len(d),80)
        self.assertEqual(len(p),80)
        self.assertFalse(d&p)
        self.assertEqual({x>>62 for x in d},{1})
        self.assertEqual({x>>62 for x in p},{2})
        self.assertTrue(all(0 <= x < 2**64 for x in d|p))

    def test_independent_sha_formula(self):
        for domain,tag in DOMAINS.items():
            items=["eca01-seeds-v2",domain,"policy","E1",19]
            encoded=json.dumps(items,separators=(",",":"),sort_keys=True).encode()
            expected=(tag<<62)|(int.from_bytes(hashlib.sha256(encoded).digest()[:8],"big")&((1<<62)-1))
            self.assertEqual(seed(domain,"policy","E1",19),expected)

    def test_no_collisions_against_historical_inventory(self):
        c=check_design()
        self.assertEqual(c["historical_reserved_seeds"],103)
        self.assertEqual(c["historical_T13_overlap"],4)
        self.assertEqual(c["pilot_historical_overlap"],0)
        self.assertEqual(c["development_historical_overlap"],0)
        self.assertEqual(c["development_pilot_overlap"],0)

    def test_additional_known_collision_fails_including_negative_alias(self):
        p=seed("pilot-v2","environment","E0",0)
        for value in (p,-p):
            with self.assertRaises(journal.IntegrityError):
                check_design([value])
        with self.assertRaises(journal.IntegrityError):
            make_plan("no-go","a"*32,123,additional_known=[p])

    def test_reject_invalid_derivation_keys(self):
        for args in (("x","policy","E0",0),("pilot-v2","x","E0",0),
                     ("pilot-v2","policy","E2",0),("pilot-v2","policy","E0",20),
                     ("pilot-v2","policy","E0",True)):
            with self.assertRaises(journal.IntegrityError):
                seed(*args)

    def test_roster_balance_and_pairing(self):
        p=roster(PILOT_ID)
        self.assertEqual(len(p),160)
        self.assertEqual(len({a["run_id"] for a in p}),160)
        self.assertEqual(sum(a["target"] for a in p),320000)
        for r in range(20):
            for f in ("E0","E1"):
                block=[a for a in p if a["replicate"]==r and a["fixture"]==f]
                self.assertEqual(len(block),4)
                self.assertEqual(len({a["policy"] for a in block}),4)
                for stream in ("environment","policy"):
                    self.assertEqual({a[stream+"_seed"] for a in block},
                                     {seed("pilot-v2",stream,f,r)})
        self.assertFalse({a["run_id"] for a in p}&{a["run_id"] for a in legacy.assignments("ECA01-pilot-candidate")})
        self.assertEqual(len(roster(DEVELOPMENT_ID,technical=True)),8)

    def test_checked_in_artifacts_exact(self):
        root=Path(__file__).resolve().parents[1]/"research"
        for name,rows in (
            ("ECA-01-PRQ-F02-Pilot-Roster-v2-CANDIDATE.csv",roster(PILOT_ID)),
            ("ECA-01-PRQ-F02-Development-Roster-v2.csv",roster(DEVELOPMENT_ID,technical=True))):
            self.assertEqual((root/name).read_text(),roster_csv(rows))
        self.assertEqual(json.loads((root/"ECA-01-PRQ-F02-Historical-Seed-Inventory.json").read_text()),historical_inventory())

    def test_manifests_use_v2_and_bind_exclusion_and_source(self):
        client=StdioWitnessClient(["/unused"],"a"*32,123)
        plan=make_plan(PILOT_ID,client.store_id,client.uid,additional_known=[987654321])
        self.assertEqual(plan,validate_plan(plan,client))
        self.assertEqual(plan["seed_design"]["additional_known"],[987654321])
        self.assertNotEqual(plan["seed_design"]["exclusion_sha256"],
                           make_plan(PILOT_ID,client.store_id,client.uid)["seed_design"]["exclusion_sha256"])
        for a in plan["assignments"]:
            cfg=plan["manifests"][a["run_id"]]
            self.assertEqual(cfg["environment_seed"],a["environment_seed"])
            self.assertEqual(cfg["policy_seed"],a["policy_seed"])
            self.assertEqual(cfg["seed_design"],plan["seed_design"])
        self.assertEqual(plan["seed_design"]["disposition"],"prospective-not-approved")
        self.assertIsNone(plan["approval_reference"])

    def test_reject_mixed_seed_and_manifest_or_old_plan(self):
        client=StdioWitnessClient(["/unused"],"a"*32,123)
        plan=make_plan(PILOT_ID,client.store_id,client.uid)
        for field in ("environment_seed","policy_seed","seed_namespace"):
            tampered=copy.deepcopy(plan)
            tampered["assignments"][0][field]="old" if field=="seed_namespace" else 42
            with self.assertRaises(journal.IntegrityError):
                validate_plan(tampered,client)
        tampered=copy.deepcopy(plan)
        key=tampered["assignments"][0]["run_id"]
        tampered["manifests"][key]["policy_seed"]=42
        with self.assertRaises(journal.IntegrityError):
            validate_plan(tampered,client)
        old=hardened.make_plan("old",client.store_id,client.uid)
        with self.assertRaises((journal.IntegrityError,KeyError)):
            validate_plan(old,client)


class SeedRegisterTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        store=WitnessStore(self.root/"witness.sqlite",create=True)
        self.client=StdioWitnessClient([sys.executable,"-m","babyai.eca01_custody","request",
                                       "--store",str(store.path)],store.store_id,os.geteuid())

    def test_candidate_metadata_only_and_explicit_gate(self):
        plan=make_plan(PILOT_ID,self.client.store_id,self.client.uid)
        with SeedSeparatedRegister(self.root/"p.sqlite",self.root/"p.json",plan,self.client,create=True) as reg:
            self.assertEqual(reg.report()["counts"]["planned"],160)
            with self.assertRaisesRegex(journal.IntegrityError,"HOLD"):
                reg.start(next(iter(reg.roster)),self.root)
            self.assertEqual(reg.report()["register_events"],0)

    def test_v2_technical_execution_and_completion(self):
        plan=make_plan(DEVELOPMENT_ID,self.client.store_id,self.client.uid,technical=True)
        db,receipt=self.root/"d.sqlite",self.root/"d.json"
        with SeedSeparatedRegister(db,receipt,plan,self.client,create=True) as reg:
            key=next(iter(reg.roster))
            reg.start(key,self.root)
            first=reg.run_assignment(key,3,create=True)
            result=reg.run_assignment(key,8)
            self.assertEqual(first["count"],3)
            self.assertEqual(result["manifest"]["seed_design"]["domain"],"development-v2")
            self.assertEqual(result,reg.run_assignment(key,8))
            reg.finish(key,"completed",self.root)
            self.assertEqual(reg.report()["counts"]["completed"],1)
        with SeedSeparatedRegister(db,receipt,plan,self.client) as reg:
            self.assertEqual(reg.report()["counts"]["completed"],1)
