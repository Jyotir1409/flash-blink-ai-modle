import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from flashblink.plan import plan_status


class PlanStatusTests(unittest.TestCase):
    def test_starts_trial_and_reports_days(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"FLASHBLINK_STATE_PATH": f"{directory}/state.json"}):
                now = datetime(2026, 1, 1, tzinfo=timezone.utc)
                status = plan_status(now)
                self.assertEqual(status["trial_days_remaining"], 30)
                self.assertFalse(status["trial_ended"])

    def test_trial_ends_after_30_days(self):
        with tempfile.TemporaryDirectory() as directory:
            state_path = f"{directory}/state.json"
            started = datetime(2026, 1, 1, tzinfo=timezone.utc)
            with patch.dict(os.environ, {"FLASHBLINK_STATE_PATH": state_path}):
                plan_status(started)
                status = plan_status(started + timedelta(days=30))
                self.assertTrue(status["trial_ended"])
                self.assertIn("$359/month", status["message"])


if __name__ == "__main__":
    unittest.main()
