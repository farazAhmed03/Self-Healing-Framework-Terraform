from __future__ import annotations

import unittest

from app.drift_detector import TerraformPlanDriftDetector


class DriftDetectorTests(unittest.TestCase):
    def test_noop_is_ignored_and_replacement_is_normalized(self) -> None:
        plan = {
            "resource_changes": [
                {
                    "address": "aws_s3_bucket.ok",
                    "type": "aws_s3_bucket",
                    "change": {"actions": ["no-op"], "before": {}, "after": {}},
                },
                {
                    "address": "aws_ebs_volume.data",
                    "type": "aws_ebs_volume",
                    "change": {
                        "actions": ["delete", "create"],
                        "before": {"encrypted": False},
                        "after": {"encrypted": True},
                    },
                },
            ]
        }
        events = TerraformPlanDriftDetector().detect(plan)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].terraform_actions, ["replace"])


if __name__ == "__main__":
    unittest.main()
