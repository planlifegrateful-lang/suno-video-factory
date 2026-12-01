"""Safety/readiness tests for the local publish-sync status server."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "server")))
import sync_server


class TestRightsReadiness(unittest.TestCase):
    def test_rights_must_be_explicitly_cleared(self):
        self.assertFalse(sync_server.rights_review_complete({}))
        self.assertFalse(sync_server.rights_review_complete({"rights_status": "needs_review"}))
        self.assertFalse(sync_server.rights_review_complete({
            "rights": {"audio": "owned", "visuals": "NEEDS_REVIEW", "voice": "licensed"}
        }))

    def test_all_asset_rights_cleared(self):
        self.assertTrue(sync_server.rights_review_complete({
            "rights": {"audio": "owned", "visuals": "licensed", "voice": "original"}
        }))

    def test_legacy_scalar_rights_status_supported(self):
        self.assertTrue(sync_server.rights_review_complete({"rights_status": "verified"}))
        self.assertFalse(sync_server.rights_review_complete({"rights_status": "unknown"}))

    def test_channel_state_is_not_assumed_connected(self):
        self.assertIsNone(sync_server.CHANNELS["youtube"]["connected"])
        self.assertIsNone(sync_server.CHANNELS["tiktok"]["connected"])

    def test_job_id_path_traversal_rejected(self):
        self.assertIsNone(sync_server.job_by_id("../secret"))
        self.assertIsNone(sync_server.job_by_id(".."))
        self.assertIsNone(sync_server.job_by_id("folder\\\\file"))


if __name__ == "__main__":
    unittest.main()
