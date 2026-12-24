import unittest
from model import State, choices, trace, step, explore, rollback_observation, release_usable

BOOT = ("authorized_genesis", "confirm_head", "query_latest", "bind_genesis")
SUBMIT = ("prepare_run", "local_db_commit", "local_receipt_commit", "submit_once")
COMMIT = ("deliver_commit", "accept_matching_ack", "settle_regular")
PRE = ("confirm_head", "query_latest", "stage_regular", "accept_regular",
       "accept_archive_ack_1", "quarantine_replay_1")
TERM = ("prepare_terminal", "local_db_commit", "local_receipt_commit", "submit_once",
        *COMMIT)
POST = ("confirm_head", "query_latest", "stage_regular", "accept_regular",
        "accept_archive_ack_2")

class ModelTests(unittest.TestCase):
    def names(self,s):
        return set(dict(choices(s)))
    def test_normal_terminal_trace(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,*PRE,*TERM,*POST,"release_terminal")
        self.assertTrue(release_usable(s))
        self.assertEqual(s.ever,3)
        self.assertNotIn("release_terminal", self.names(s))
    def test_terminal_requires_pre_and_post_evidence(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT)
        self.assertNotIn("prepare_terminal",self.names(s))
        s = trace(*PRE,*TERM,initial=s)
        self.assertNotIn("release_terminal",self.names(s))
        s = trace(*POST,initial=s)
        self.assertIn("release_terminal",self.names(s))
    def test_ack_loss_indistinguishable_visible_client(self):
        a = trace(*BOOT,*SUBMIT,"drop_request","timeout_hold")
        b = trace(*BOOT,*SUBMIT,"deliver_commit","drop_commit_ack","timeout_hold")
        self.assertEqual((a.mode,a.tx,a.db,a.receipt,a.wire_ack),
                         (b.mode,b.tx,b.db,b.receipt,b.wire_ack))
        self.assertNotEqual(a.ever,b.ever)
        self.assertNotIn("submit_once",self.names(b))
    def test_late_ack_in_same_session_is_evidence_only(self):
        s = trace(*BOOT,*SUBMIT,"deliver_commit","timeout_hold","retain_late_ack")
        self.assertEqual(s.mode,"HOLD")
        self.assertTrue(s.late_ack)
        self.assertEqual(s.tx,1)
    def test_restart_ack_is_evidence_only(self):
        s = trace(*BOOT,*SUBMIT,"deliver_commit","restart_hold","retain_late_ack")
        self.assertEqual(s.mode,"HOLD")
        self.assertFalse(s.ack_fresh)
    def test_local_timeout_does_not_fence(self):
        s = trace(*BOOT,*SUBMIT,"timeout_hold","deliver_commit")
        self.assertEqual(s.mode,"HOLD")
        self.assertEqual(s.witness,1)
    def test_final_noncommit_requires_fence_and_rejects_late_request(self):
        s = trace(*BOOT,*SUBMIT,"timeout_hold")
        self.assertNotIn("read_final_noncommit",self.names(s))
        s = trace("fence_old_mutation","read_final_noncommit","reject_or_duplicate_delivery",initial=s)
        self.assertEqual(s.ever,0)
        self.assertEqual(s.resolved,"NONCOMMIT")
        self.assertNotIn("submit_once",self.names(s))
    def test_duplicate_at_most_once(self):
        s = trace(*BOOT,*SUBMIT,"duplicate_message","deliver_commit","reject_or_duplicate_delivery",
                  "accept_matching_ack","settle_regular")
        self.assertEqual(s.ever,1)
        self.assertEqual(s.witness,1)
    def test_restore_cannot_be_promoted_by_old_message(self):
        s = trace(*BOOT,*SUBMIT,"duplicate_message","deliver_commit","restore_witness_copy")
        self.assertFalse(s.authoritative)
        self.assertNotIn("deliver_commit",self.names(s))
        self.assertNotIn("read_final_noncommit",self.names(s))
        self.assertEqual(s.ever,1)
    def test_rollback_boundary(self):
        self.assertEqual(rollback_observation(1,0),"STALE")
        self.assertEqual(rollback_observation(0,0),"NO_DETECTION_FROM_F02_ALONE")
    def test_restore_f02_cannot_supply_latest(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,"confirm_head","lose_f02_continuity")
        self.assertNotIn("query_latest",self.names(s))
        self.assertEqual(s.mode,"HOLD")
    def test_timeout_budget_does_not_remove_inflight_request(self):
        s = trace(*BOOT,*SUBMIT,"tick","tick")
        self.assertEqual(s.mode,"HOLD")
        self.assertIn("deliver_commit",self.names(s))
    def test_partial_archive_is_incident_not_regular(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,"confirm_head","query_latest","stage_regular","partial_archive_lost")
        self.assertTrue(s.incident)
        self.assertEqual(s.stored,0)
        self.assertEqual(s.mode,"HOLD")
    def test_archive_ack_loss_no_terminal_progress(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,"confirm_head","query_latest","stage_regular","accept_regular","drop_archive_ack_1")
        self.assertTrue(s.stored & 1)
        self.assertEqual(s.archive_known,0)
        self.assertNotIn("prepare_terminal",self.names(s))
        s = step(s,"read_archive_befund_1")
        self.assertEqual(s.mode,"HOLD")
    def test_archive_loss_does_not_allow_overwrite_or_current_release(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,*PRE,*TERM,*POST,"release_terminal","archive_loss_2")
        self.assertTrue(s.released)
        self.assertFalse(release_usable(s))
        self.assertTrue(s.archived_ever & 2)
        self.assertNotIn("stage_regular",self.names(s))
    def test_pre_archive_loss_after_terminal_blocks_release(self):
        s = trace(*BOOT,*SUBMIT,*COMMIT,*PRE,*TERM,*POST,"archive_loss_1")
        self.assertNotIn("release_terminal", self.names(s))
        self.assertFalse(release_usable(s))
        self.assertTrue(s.archived_ever & 1)

    def test_positive_reconciliation_separate_authorization(self):
        s = trace(*BOOT,*SUBMIT,"deliver_commit","drop_commit_ack","timeout_hold",
                  "read_positive_befund","confirm_head","query_latest","review_disposition",
                  "stage_regular","accept_regular","accept_archive_ack_1","quarantine_replay_1")
        self.assertNotIn("resume_next_step",self.names(s))
        s = trace("authorize_abstract_resume","resume_next_step",initial=s)
        self.assertEqual(s.mode,"READY")
        self.assertEqual(s.prepared,1)
        self.assertEqual(s.disposed,1)
        self.assertEqual(s.ever,1)
        self.assertIn("prepare_terminal",self.names(s))
    def test_invalid_ack_halts(self):
        s = trace(*BOOT,*SUBMIT,"reject_wrong_ack")
        self.assertEqual(s.mode,"HOLD")
    def test_bounded_exploration(self):
        results = explore(max_depth=30,max_states=200_000)
        self.assertGreater(results["states"],100)
        self.assertGreater(results["released_states"],0)
        self.assertFalse(results["state_limit_hit"])

if __name__ == "__main__":
    unittest.main()
