"""Regression checks for the offline v2 candidate and its shared caps."""
from pathlib import Path
import tempfile
import unittest

import numpy as np
from PIL import Image

from benchmark import reserve_budget, settle
from evaluation.artifacts import RoundStore, read_json
from evaluation.private_review import blind_review, prepare_zip
from evaluation.regions import ORIGINAL, verify_original
from evaluation.review_scores import NA, episode_summary, summarize
from protocol_review import FOLDER, MASK_ROUNDS, candidate, editable_mask, mask_pack, verify_plans
from providers.transport import ProviderError


class RevisedProtocolTests(unittest.TestCase):
    def test_plan_cohort_chains_and_masks(self):
        plans = candidate()
        verify_plans(plans)
        masks, fixed = mask_pack()
        for n in MASK_ROUNDS:
            names = plans["sequential"][n - 1]["allowed_edit_regions"]
            area = editable_mask(masks, names, fixed)
            self.assertFalse(np.any(area & fixed))
            self.assertLess(area.sum(), 40_000)
        for combined in plans["combined"]:
            origin = plans["sequential"][combined["milestone"] - 1]
            self.assertEqual(combined["target_checks"], origin["milestone_targets"])
            self.assertEqual(combined["input_round"], 0)

    def test_cannot_reward_reversing_a_failed_edit(self):
        plan = candidate()["reversible"][:4]
        scores = read_json(FOLDER / "scoring.json")["automation"]
        def result(number, key, decision):
            return {"generation": {"round": number}, "human_review": {"targets": {key: decision}}, "automatic": {}}
        entries = [result(1, "pair_01", "partial"), result(2, "pair_01", "pass"),
                   result(3, "pair_02", "pass"), result(4, "pair_02", "pass")]
        summary = summarize(plan, entries, scores, spend={"actual_cost_usd":0.08})
        self.assertEqual(summary["timeline"][1]["statuses"]["reversal"], "missing_prerequisite")
        self.assertEqual(summary["unconditional_round_trip_success"], .5)
        self.assertEqual(summary["cost_per_success_usd"], .04)
        timing = episode_summary([NA, "fail", NA, "pass", NA, "fail", NA, "fail"])
        self.assertEqual(timing["first_observed_failure"], 2)
        self.assertEqual(timing["first_confirmed_recovery"], 4)
        self.assertEqual(timing["permanent_failure_from"], 6)
        self.assertEqual(timing["failure_streaks"][-1], {"start":6,"end":8,"rounds":2})

    def test_wave_wallet_cap_spans_models_and_keeps_uncertain_hold(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "spend.sqlite"
            limits = {"maximum":7, "cap":25, "total_cap":40, "per_model_limit":10, "total_limit":20,
                      "release_settled":True, "wallet_models":["qwen","nano"], "wallet_cap":12}
            reserve_budget(db, "qwen", "sequential", 1, **limits)
            with self.assertRaisesRegex(ProviderError, "combined_wallet_cap"):
                reserve_budget(db, "nano", "sequential", 1, **limits)
            settle(db, "qwen", "sequential", 1, 5)
            reserve_budget(db, "nano", "sequential", 1, **limits)

    def test_blinded_sheet_key_and_private_archive_use_saved_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = ORIGINAL.read_bytes()
            original_hash = verify_original()["sha256"]
            specimens = []
            for name in ("alpha", "bravo", "charlie"):
                store = RoundStore(root, "sequential", name)
                store.reserve(1, exact_model=name, prompt="Synthetic test input only", input_bytes=source)
                store.save_output(1, source, model_version=None, usage={}, duration=None, estimated_cost={})
                specimens.append(({}, store))
            key = root / "secret" / "assignments.json"
            self.assertEqual(blind_review(root / "reviewer", key, specimens, "sequential"), 1)
            self.assertEqual(blind_review(root / "reviewer", key, specimens, "sequential"), 1)
            self.assertEqual(sorted(read_json(key)["assignments"]["1"].values()), ["alpha","bravo","charlie"])
            with Image.open(root / "reviewer" / "round-001" / "A.png") as panel:
                self.assertFalse(any(label in str(panel.info) for label in ("alpha","bravo","charlie")))
            archive = prepare_zip(root / "archives", "alpha", [(specimens[0][1], [1])], original_hash)
            self.assertTrue(archive.is_file())
            self.assertEqual(prepare_zip(root / "archives", "alpha", [(specimens[0][1], [1])], original_hash), archive)
