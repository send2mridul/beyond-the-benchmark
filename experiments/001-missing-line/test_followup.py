import itertools
import unittest

import followup
import incident


class TestFollowup(unittest.TestCase):
    def test_length_and_decoys_are_held_constant(self):
        cases = list(followup.cases())
        self.assertEqual(len(cases), 60)
        for _, group in itertools.groupby(cases, key=lambda case: case.group):
            batch = list(group)
            self.assertEqual([c.condition for c in batch], ["clean"] * 3 + ["missing", "conflict"])
            layouts = []
            for case in batch:
                self.assertEqual(len(case.lines), 8)
                linked = incident.view(case.lines, case.order, "linked")
                self.assertEqual(len(linked), 5)
                layouts.append([(i, line) for i, line in enumerate(case.lines) if line not in linked])
            self.assertTrue(all(layout == layouts[0] for layout in layouts))
            for case in batch[:3]:
                self.assertEqual(sum(a != b for a, b in zip(case.lines, batch[3].lines)), 1)

    def test_held_out_wording_for_every_cause(self):
        self.assertEqual(set(followup.UNSEEN), set(incident.MESSAGES))
        for case in followup.cases():
            if case.wording == "unseen":
                self.assertNotIn(followup.UNSEEN[case.expected], incident.MESSAGES[case.expected])
                self.assertTrue(any(line.endswith(followup.UNSEEN[case.expected]) for line in case.lines))

    def test_correlated_rules_ignore_decoys_and_abstain_on_conflict(self):
        lines = ["order=O-1 msg=M-1 fulfillment requested",
                 "msg=M-11 insufficient inventory", "msg=M-1 address review"]
        self.assertEqual(followup.correlated_rules("O-1", lines), "address")
        self.assertEqual(followup.correlated_rules("O-1", lines + ["msg=M-1 worker unavailable"]), "unknown")

    def test_abort_retains_failed_rows(self):
        def fail(order, lines):
            raise OSError("Unavailable")

        rows, status = followup.evaluate(list(followup.cases())[:5], {"test": fail}, {})
        self.assertEqual(status, "aborted after three errors")
        self.assertEqual([row["prediction"] for row in rows], ["ERROR"] * 3)
        self.assertEqual([row["error"] for row in rows], ["OSError"] * 3)
