import unittest
from unittest.mock import patch
import incident as inc


class TestIncident(unittest.TestCase):
    def test_counterfactuals(self):
        batch = list(inc.cases())
        self.assertEqual(len(batch), 48)
        for i in range(0, 48, 4):
            group = batch[i:i+4]
            control = group[-1]
            self.assertEqual(control.answer, "unknown")
            for c in group[:3]:
                self.assertEqual(tuple(line for line in c.lines if line != c.evidence), control.lines)
                self.assertIn(c.evidence, inc.view(c.lines, c.order, "linked"))
                self.assertNotIn(c.order, c.evidence)
            self.assertEqual(len(inc.view(control.lines, control.order, "linked")), 4)

    def test_no_partial_or_unrelated_ids(self):
        lines = ["order=O-1 msg=M-1", "msg=M-11 worker unavailable",
                 "order=O-10 msg=M-2", "msg=M-1 broker accepted"]
        self.assertEqual(inc.view(lines, "O-1", "linked"), [lines[0], lines[3]])

    def test_missing_unsupported_and_error_are_distinct(self):
        rows = [{"group":i, "expected":"unknown", "prediction":x} for i,x in enumerate( ["address", "ERROR", "unknown"])]
        self.assertEqual(inc.score(rows), dict(diagnosed_correctly=0, same_correct_label_after_removal=0, diagnosable=0,
                         unsupported_diagnoses=1, missing=3, failures=1))

    def test_model_payload_and_mocked_reply(self):
        with patch.object(inc, "request", return_value={"answers":{"blocker":{"choice":"unknown"}}}) as req:
            self.assertEqual(inc.decide("O-1", ["order=O-1 pending"]), "unknown")
            path, payload = req.call_args.args
            self.assertEqual(path, "/v1/systemone")
            self.assertEqual(payload["state"], "order=O-1 pending")
            self.assertEqual(set(payload), {"model", "state", "questions"})

    def test_paired_measurement(self):
        rows = [{"group":i, "expected":label, "prediction":"stock"}
                for i in [0, 1] for label in ["stock", "unknown"]]
        rows[-1]["prediction"] = "unknown"
        self.assertEqual(inc.score(rows)["same_correct_label_after_removal"], 1)

    def test_baseline_has_no_oracle(self):
        batch = list(inc.cases())
        self.assertEqual(inc.rules(inc.view(batch[0].lines, batch[0].order, "linked")), "address")
        self.assertEqual(inc.rules(inc.view(batch[4].lines, batch[4].order, "linked")), "unknown")


if __name__ == "__main__":
    unittest.main()
