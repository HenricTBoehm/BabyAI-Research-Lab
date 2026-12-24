from contextlib import closing
import os
import socket
import sys
import subprocess
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch

from babyai.eca01.journal import IntegrityError, digest
from babyai.eca01.experiment import run
from babyai.eca01_custody import WitnessStore,WitnessClient,StdioWitnessClient,AnchoredJournal,serve,state
from babyai.eca01_hardened import HardenedRegister,make_plan,diagnose
from babyai.eca01_registry import make_plan as legacy_plan


class CustodyTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.archive=self.root/"custodian"
        self.archive.mkdir()
        self.local=self.root/"operator"
        self.local.mkdir()
        self.store=WitnessStore(self.archive/"witness.sqlite",create=True)
        self.command=(sys.executable,"-m","babyai.eca01_custody","request","--store",str(self.archive/"witness.sqlite"))
        self.client=StdioWitnessClient(self.command,self.store.store_id,os.getuid())
        self.db=self.local/"journal.sqlite"
        self.receipt=self.local/"receipt.json"
        self.manifest={"test":"manifest"}
        self.stream="test:stream"

    def journal(self,create=False,stream=None,manifest=None):
        return AnchoredJournal(self.db,self.receipt,manifest or self.manifest,self.client,
                               stream or self.stream,create=create)

    def snapshot(self):
        return self.db.read_bytes(),self.receipt.read_bytes()

    def restore(self,snapshot):
        self.db.write_bytes(snapshot[0])
        self.receipt.write_bytes(snapshot[1])

    def test_exact_reopen_and_witness_chain(self):
        with self.journal(True) as j:
            j.append({"x":1})
            j.append({"x":2})
            expected=j.check()
        with self.journal() as j:
            self.assertEqual(j.check(),expected)
            self.assertEqual(j.events,[{"x":1},{"x":2}])
        self.assertEqual(self.store.audit(self.stream),expected)

    def test_rollback_of_both_local_artifacts(self):
        with self.journal(True) as j:
            j.append({"x":1})
        previous=self.snapshot()
        with self.journal() as j:
            j.append({"x":2})
        self.restore(previous)
        with self.assertRaisesRegex(IntegrityError,"witness/local mismatch"):
            self.journal()
        self.assertEqual(self.client.head(self.stream)["count"],2)
        self.assertFalse(diagnose(self.db,self.receipt,self.client,self.stream)["heads_match"])

    def test_db_only_and_receipt_only_rollback(self):
        with self.journal(True) as j:
            j.append({"x":1})
        early=self.snapshot()
        with self.journal() as j:
            j.append({"x":2})
        late=self.snapshot()
        self.db.write_bytes(early[0])
        with self.assertRaises(IntegrityError):
            self.journal()
        self.restore(late)
        self.receipt.write_bytes(early[1])
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_missing_local_pair_not_recreated(self):
        with self.journal(True):
            pass
        self.db.unlink()
        self.receipt.unlink()
        with self.assertRaises(IntegrityError):
            self.journal()
        with self.assertRaises(IntegrityError):
            self.journal(True)
        self.assertFalse(self.db.exists())

    def test_missing_witness_reject_existing_no_enroll(self):
        with self.journal(True):
            pass
        with self.assertRaises(IntegrityError):
            self.journal(stream="test:absent")
        with self.assertRaises(IntegrityError):
            self.journal(True,stream="test:absent")
        self.assertIsNone(self.client.head("test:absent"))

    def test_wrong_store_and_uid(self):
        different=StdioWitnessClient(self.command,"0"*32,os.getuid())
        with self.assertRaises(IntegrityError):
            different.head(self.stream)
        wrong_peer=StdioWitnessClient(self.command,self.store.store_id,os.getuid()+1)
        with self.assertRaises(IntegrityError):
            wrong_peer.head(self.stream)

    def test_stale_cas_duplicate_and_gap(self):
        c=digest(self.manifest)
        genesis=state(c,0,c)
        self.client.enroll(self.stream,genesis)
        with self.assertRaises(IntegrityError):
            self.client.enroll(self.stream,genesis)
        nxt=state(c,1,digest("event"))
        with self.assertRaises(IntegrityError):
            self.client.advance(self.stream,genesis,state(c,2,digest("gap")))
        self.client.advance(self.stream,genesis,nxt)
        with self.assertRaises(IntegrityError):
            self.client.advance(self.stream,genesis,nxt)
        self.assertEqual(self.store.audit(self.stream),nxt)

    def test_failure_before_local_commit(self):
        with self.journal(True) as j:
            with patch.object(j.local,"append",side_effect=OSError("before commit")):
                with self.assertRaises(OSError):
                    j.append({"x":1})
            self.assertTrue(j.poisoned)
        self.assertEqual(self.client.head(self.stream)["count"],0)
        self.assertTrue(Path(str(self.db)+".custody-pending").exists())
        with self.assertRaisesRegex(IntegrityError,"Pending"):
            self.journal()

    def test_local_commit_receipt_failure(self):
        with self.journal(True) as j:
            with patch("babyai.eca01.journal.write_receipt",side_effect=OSError("receipt")):
                with self.assertRaises(OSError):
                    j.append({"x":1})
            self.assertEqual(j.local._meta()[1],1)
            self.assertEqual(self.client.head(self.stream)["count"],0)
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_failure_before_external_commit(self):
        with self.journal(True) as j:
            with patch.object(self.client,"advance",side_effect=OSError("offline")):
                with self.assertRaises(OSError):
                    j.append({"x":1})
            self.assertEqual(j.count,1)
        self.assertEqual(self.client.head(self.stream)["count"],0)
        info=diagnose(self.db,self.receipt,self.client,self.stream)
        self.assertTrue(info["pending"])
        self.assertFalse(info["heads_match"])
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_lost_ack_after_external_commit(self):
        with self.journal(True) as j:
            original=self.client.advance
            def lost(*args):
                original(*args)
                raise OSError("lost ACK")
            with patch.object(self.client,"advance",side_effect=lost):
                with self.assertRaises(OSError):
                    j.append({"x":1})
            self.assertTrue(j.poisoned)
        info=diagnose(self.db,self.receipt,self.client,self.stream)
        self.assertTrue(info["heads_match"])
        self.assertTrue(info["pending"])
        self.assertEqual(info["disposition"],"HOLD-reconciliation-required")
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_enrollment_ack_loss_cannot_recreate(self):
        original=self.client.enroll
        def lost(*args):
            original(*args)
            raise OSError("lost genesis ACK")
        with patch.object(self.client,"enroll",side_effect=lost):
            with self.assertRaises(OSError):
                self.journal(True)
        self.assertFalse(self.db.exists())
        self.assertEqual(self.client.head(self.stream)["count"],0)
        with self.assertRaises(IntegrityError):
            self.journal(True)

    def test_service_unavailable_halts(self):
        with self.journal(True) as j:
            self.client.command=("/nonexistent-custodian-broker",)
            with self.assertRaises(OSError):
                j.append({"x":1})
            self.assertTrue(j.poisoned)
            self.assertEqual(j.count,0)
        with self.assertRaises(OSError):
            self.journal()

    def test_second_cooperating_writer_rejected(self):
        with self.journal(True):
            with self.assertRaises(BlockingIOError):
                self.journal()

    def test_store_restart_preserves_identity_and_head(self):
        with self.journal(True) as j:
            j.append({"x":1})
        expected=self.client.head(self.stream)
        restarted=WitnessStore(self.archive/"witness.sqlite")
        self.assertEqual(restarted.store_id,self.store.store_id)
        self.assertEqual(restarted.audit(self.stream),expected)

    def register(self,plan=None,create=False):
        if plan is None:
            plan=make_plan("custody-test",self.store.store_id,os.getuid(),technical=True)
        return HardenedRegister(self.db,self.receipt,plan,self.client,create=create)

    def test_register_rollback(self):
        with self.register(create=True):
            pass
        early=self.snapshot()
        with self.register() as r:
            key=next(iter(r.roster))
            r.finish(key,"not-run",reason="technical disposition")
            self.assertEqual(r.report()["counts"]["not-run"],1)
        self.restore(early)
        with self.assertRaises(IntegrityError):
            self.register()
        self.assertEqual(self.client.head("register:custody-test")["count"],1)

    def test_hardened_assignment_exact_replay_and_completes(self):
        artifacts=self.local/"runs"
        artifacts.mkdir()
        with self.register(create=True) as r:
            key=next(iter(r.roster))
            a=r.roster[key]
            r.start(key,artifacts)
            first=r.run_assignment(key,3,create=True)
            result=r.run_assignment(key,8)
            replay=r.run_assignment(key,8)
            self.assertEqual(result,replay)
            self.assertEqual(first["count"],3)
            # Same learning/evaluation results as legacy with same non-roster seeds.
            reference=run(self.local/"reference.sqlite",self.local/"reference.json",
                          name=a["fixture"],policy=a["policy"],environment_seed=a["environment_seed"],
                          policy_seed=a["policy_seed"],target=8)
            self.assertEqual({k:v for k,v in result.items() if k not in ("manifest","head")},
                             {k:v for k,v in reference.items() if k not in ("manifest","head")})
            before=[(artifacts/a[x]).read_bytes() for x in ("db","receipt")]
            r.finish(key,"completed",artifacts)
            self.assertEqual(before,[(artifacts/a[x]).read_bytes() for x in ("db","receipt")])
            self.assertEqual(r.report()["counts"]["completed"],1)
            self.assertEqual(self.client.head("run:"+key)["count"],8)
            self.assertEqual(self.client.head("register:custody-test")["count"],2)
        with self.register() as r:
            self.assertEqual(r.report()["counts"]["completed"],1)

    def test_complete_rejects_reused_whole_run_from_other_study(self):
        artifacts=self.local/"runs"
        artifacts.mkdir()
        with self.register(create=True) as r:
            key=next(iter(r.roster))
            a=r.roster[key]
            r.start(key,artifacts)
            r.run_assignment(key,8,create=True)
        other=make_plan("other",self.store.store_id,os.getuid(),technical=True)
        with HardenedRegister(self.local/"other.sqlite",self.local/"other.json",other,self.client,create=True) as r:
            key2=next(iter(r.roster))
            b=r.roster[key2]
            r.start(key2,artifacts)
            for x in ("db","receipt"):
                shutil.copyfile(artifacts/a[x],artifacts/b[x])
            with self.assertRaises(IntegrityError):
                r.finish(key2,"completed",artifacts)
            self.assertEqual(r.report()["counts"]["started"],1)

    def test_completed_requires_witness_and_rejects_rolled_back_run(self):
        artifacts=self.local/"runs"
        artifacts.mkdir()
        with self.register(create=True) as r:
            key=next(iter(r.roster))
            a=r.roster[key]
            r.start(key,artifacts)
            r.run_assignment(key,3,create=True)
            paths=[artifacts/a[x] for x in ("db","receipt")]
            old=[p.read_bytes() for p in paths]
            r.run_assignment(key,8)
            for p,b in zip(paths,old):
                p.write_bytes(b)
            with self.assertRaises(IntegrityError):
                r.run_assignment(key,8)
            with self.assertRaises(IntegrityError):
                r.finish(key,"completed",artifacts)
            r.finish(key,"incomplete",artifacts,"rollback detected")
            self.assertEqual(r.report()["counts"]["incomplete"],1)

    def test_pilot_stays_blocked_and_technical_seeds_disjoint(self):
        plan=make_plan("candidate",self.store.store_id,os.getuid())
        tech=make_plan("tech",self.store.store_id,os.getuid(),technical=True)
        def seeds(p):
            return {a[k] for a in p["assignments"] for k in ("environment_seed","policy_seed")}
        self.assertFalse(seeds(tech)&seeds(legacy_plan("candidate")))
        with self.register(plan,True) as r:
            self.assertEqual(r.report()["counts"]["planned"],160)
            with self.assertRaisesRegex(IntegrityError,"HOLD"):
                r.start(next(iter(r.roster)),self.local)

    def test_journal_anchor_before_learn(self):
        from babyai.eca01.learner import Learner
        artifacts=self.local/"runs"
        artifacts.mkdir()
        with self.register(create=True) as r:
            key=next(iter(r.roster))
            r.start(key,artifacts)
            original=Learner.commit
            observed=[]
            def checked(learner,*args,**kwargs):
                observed.append(self.client.head("run:"+key)["count"])
                return original(learner,*args,**kwargs)
            with patch.object(Learner,"commit",checked):
                r.run_assignment(key,4,create=True)
            self.assertEqual(observed,[1,2,3,4])

    def test_unix_socket_peer_credentials_when_supported(self):
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM):
                pass
        except PermissionError:
            self.skipTest("Execution sandbox blocks AF_UNIX sockets")
        path=self.archive/"w.sock"
        ready,stop=threading.Event(),threading.Event()
        thread=threading.Thread(target=serve,args=(self.store,path,os.getuid()),
                                kwargs={"ready":ready,"stop":stop},daemon=True)
        thread.start()
        try:
            self.assertTrue(ready.wait(3))
            client=WitnessClient(path,self.store.store_id,os.getuid())
            self.assertIsNone(client.head(self.stream))
            with self.assertRaises(IntegrityError):
                WitnessClient(path,self.store.store_id,os.getuid()+1).head(self.stream)
        finally:
            stop.set()
            thread.join(4)

    def test_preexisting_anchor_prevents_start(self):
        artifacts=self.local/"runs"
        artifacts.mkdir()
        with self.register(create=True) as r:
            key=next(iter(r.roster))
            cfg=r.plan["manifests"][key]
            h=digest(cfg)
            self.client.enroll("run:"+key,state(h,0,h))
            with self.assertRaisesRegex(IntegrityError,"already enrolled"):
                r.start(key,artifacts)
            self.assertEqual(r.report()["counts"]["planned"],8)

    def test_trust_boundary_rollback_of_all_three_stores(self):
        # If the *independent custodian itself* is rolled back, a single witness
        # cannot establish monotonicity. Deliberate demonstration, not protection.
        with self.journal(True) as j:
            j.append({"x":1})
        early=self.snapshot()
        witness_bytes=(self.archive/"witness.sqlite").read_bytes()
        with self.journal() as j:
            j.append({"x":2})
        self.restore(early)
        (self.archive/"witness.sqlite").write_bytes(witness_bytes)
        with self.journal() as j:
            self.assertEqual(j.count,1)

    def test_missing_store_not_recreated_and_new_identity_rejected(self):
        with self.journal(True):
            pass
        path=self.archive/"witness.sqlite"
        path.unlink()
        with self.assertRaises((IntegrityError,subprocess.CalledProcessError)):
            self.journal()
        self.assertFalse(path.exists())
        replacement=WitnessStore(path,create=True)
        self.assertNotEqual(replacement.store_id,self.store.store_id)
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_witness_tail_mutation_detected(self):
        import sqlite3
        with self.journal(True) as j:
            j.append({"x":1})
        with closing(sqlite3.connect(self.archive/"witness.sqlite")) as db, db:
            db.execute("DELETE FROM anchors WHERE count=1")
        with self.assertRaises(IntegrityError):
            self.journal()

    def test_config_and_existing_store_enrollment_rejected(self):
        with self.journal(True):
            pass
        with self.assertRaises(IntegrityError):
            self.journal(manifest={"test":"changed"})
        with self.assertRaises(FileExistsError):
            WitnessStore(self.archive/"witness.sqlite",create=True)
