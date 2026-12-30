import unittest
from unittest.mock import patch

import conflict_followup as conflict
import incident


class TestConflictFollowup(unittest.TestCase):
    def test_paired_payload_changes_only_the_conflict_instruction(self):
        case = next(conflict.cases())
        with patch.object(incident, "request", return_value={"answers": {"blocker": {"choice": "unknown"}}}) as send:
            incident.decide(case["order"], case["lines"])
        self.assertEqual(send.call_args.args, ("/v1/systemone", conflict.payload(case, "original")))
        changed = conflict.payload(case, "explicit")
        blocker = changed["questions"]["blocker"]
        self.assertTrue(blocker["instructions"].endswith(conflict.CLARIFICATION))
        blocker["instructions"] = blocker["instructions"].removesuffix(conflict.CLARIFICATION)
        self.assertEqual(changed, conflict.payload(case, "original"))

    def test_fixtures_and_pairing(self):
        cases = list(conflict.cases())
        self.assertEqual(len(cases), 18)
        self.assertTrue(all(len(case["lines"]) == 5 for case in cases))
        self.assertTrue(all(incident.view(case["lines"], case["order"], "linked") == case["lines"] for case in cases))
        with patch.object(incident, "request", return_value={"answers": {"blocker": {"choice": "unknown"}}}):
            rows, errors = conflict.run(cases)
        self.assertEqual(errors, 0)
        self.assertEqual(len(rows), 36)
        for i, (first, second) in enumerate(zip(rows[::2], rows[1::2])):
            self.assertEqual((first["group"], first["condition"]), (second["group"], second["condition"]))
            self.assertEqual((first["prompt"], second["prompt"]), conflict.ARMS[::(-1 if i % 2 else 1)])
