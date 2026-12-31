"""Regression tests for exact source, QR/OCR controls, and no-overwrite archives."""
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from evaluation.archive_views import build_archive_views
from evaluation.artifacts import MODELS, RoundStore
from evaluation.controls import controls
from evaluation.regions import ground_truth, ORIGINAL, sha256, verify_original
from evaluation.vision import cer, evaluate, normalize_image, qr_decode, text_adjudication
from experiment import control_signals


class OfflineChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.truth = ground_truth()
        cls.image = Image.open(ORIGINAL).convert("RGB")

    def test_exact_original(self):
        self.assertEqual(verify_original()["sha256"], sha256(ORIGINAL.read_bytes()))
        self.assertEqual(self.image.size, (648, 1152))
        with tempfile.TemporaryDirectory() as temporary:
            modified = Path(temporary) / "original.png"
            modified.write_bytes(ORIGINAL.read_bytes() + b"edited")
            with self.assertRaises(ValueError):
                verify_original(modified)

    def test_two_independent_qr_readers(self):
        result = qr_decode(self.image, self.truth["qr"]["expected"])
        self.assertTrue(result["full_both_exact"])

    def test_containment_without_stretch(self):
        original = Image.new("RGB", (72, 128))
        _, box = normalize_image(original, (200, 200))
        self.assertEqual(box, (44, 0, 156, 200))

    def test_character_error_rate(self):
        self.assertAlmostEqual(cer("SAVE20", "SAVE30"), 1 / 6, places=3)
        self.assertEqual(cer("9 AM", ""), 1)

    def test_reference_object_matching(self):
        result, delta, _ = evaluate(self.image, self.image, self.truth)
        self.assertEqual(int(delta.max()), 0)
        self.assertTrue(result["functional"]["price_digits_match"])
        self.assertEqual(result["fields"]["coupon"]["status"], "exact")
        self.assertEqual(result["object_geometry"]["camera"]["status"], "matched_features")

    def test_all_local_controls(self):
        for name, candidate, expected in controls(self.image, self.truth):
            with self.subTest(control=name):
                jpeg = isinstance(candidate, bytes)
                actual = Image.open(BytesIO(candidate)) if jpeg else candidate
                result, _, _ = evaluate(self.image, actual, self.truth, with_objects=False)
                self.assertEqual(control_signals(result, self.truth, jpeg), {expected} if expected else set())

    def test_qr_layout_separates_displacement_and_payload_failures(self):
        expected = {"identical": "working_in_place", "qr-shift": "working_moved",
                    "qr-wrong-destination": "wrong_destination"}
        for name, candidate, _ in controls(self.image, self.truth):
            if name not in expected and name != "qr-corrupt":
                continue
            with self.subTest(name=name):
                report, _, _ = evaluate(self.image, candidate, self.truth, with_objects=False)
                finding = report["layout_aware"]["qr"]
                if name == "qr-corrupt":
                    self.assertIn(finding["status"], {"unreadable_symbol_detected", "no_decodable_symbol"})
                    self.assertTrue(finding["visual_confirmation_needed"])
                else:
                    self.assertEqual(finding["status"], expected[name])

    def test_layout_aware_text_distinguishes_moved_and_changed_coupon(self):
        shifted = Image.new("RGB", self.image.size, self.image.getpixel((0, 0)))
        shifted.paste(self.image, (0, 32))
        report, _, _ = evaluate(self.image, shifted, self.truth)
        self.assertNotEqual(report["fields"]["coupon"]["status"], "exact")
        self.assertEqual(report["layout_aware"]["text"]["coupon"]["status"], "layout_displacement")
        changed = next(candidate for name, candidate, _ in controls(self.image, self.truth) if name == "coupon-save30")
        report, _, _ = evaluate(self.image, changed, self.truth)
        self.assertEqual(report["fields"]["coupon"]["status"], "different")
        finding = report["layout_aware"]["text"]["coupon"]
        self.assertEqual(finding["status"], "corroborated_text_difference")
        self.assertTrue(finding["visual_confirmation_needed"])
        confirmed = text_adjudication(self.truth, {"status": "reviewed", "coupon": "SAVE30", "time": "9 AM"})
        self.assertEqual(confirmed["coupon"]["status"], "confirmed_corruption")
        self.assertEqual(confirmed["time"]["status"], "confirmed_exact")
        self.assertEqual(text_adjudication(self.truth, {"status": "pending", "coupon": "SAVE30"}), {})


class ArchiveChecks(unittest.TestCase):
    def test_checkpoints_and_exact_bytes(self):
        raw = ORIGINAL.read_bytes()
        digest = sha256(raw)
        with tempfile.TemporaryDirectory() as temporary:
            store = RoundStore(temporary, "sequential", "qwen-image-3.5")
            store.reserve(1, exact_model="alibaba/qwen-image-3.5/edit", prompt="Control", input_bytes=raw)
            self.assertEqual(store.verify_chain(digest), ["needs_reconciliation"])
            with self.assertRaises(FileExistsError):
                store.reserve(1, exact_model="alibaba/qwen-image-3.5/edit", prompt="Retry", input_bytes=raw)
            store.record_provider_job(1, "fixture-job")
            path = store.save_output(1, raw, model_version=None, duration=0, usage={}, estimated_cost=0)
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(store.verify_chain(digest), ["complete"])
            store.save_evaluation(1, {"qr": "exact"})
            store.save_review(1, {"status": "checked"})
            with self.assertRaises(ValueError):
                store.reserve(2, exact_model="alibaba/qwen-image-3.5/edit", prompt="Wrong", input_bytes=b"different")
            with self.assertRaises(FileExistsError):
                store.save_output(1, raw, model_version=None, duration=0, usage={}, estimated_cost=0)
            path.write_bytes(raw + b"changed")
            with self.assertRaises(ValueError):
                store.completed(1)

    def test_missing_round_detected(self):
        with tempfile.TemporaryDirectory() as temporary:
            store = RoundStore(temporary, "reversible-edits", "gpt-image-2")
            store.path_for(2).mkdir(parents=True)
            with self.assertRaises(ValueError):
                store.verify_chain(sha256(ORIGINAL.read_bytes()))

    def test_views_wait_for_matching_rounds(self):
        raw = ORIGINAL.read_bytes()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive, views = root / "archive", root / "views"
            for model in MODELS:
                store = RoundStore(archive, "sequential", model)
                store.reserve(1, exact_model=model, prompt="Local reference", input_bytes=raw)
            self.assertEqual(build_archive_views(archive, views, "sequential"), dict.fromkeys(MODELS, 0))
            self.assertFalse((views / "comparisons").exists())
            for model in MODELS:
                store = RoundStore(archive, "sequential", model)
                store.save_output(1, raw, model_version=None, duration=0, usage={}, estimated_cost=0)
            self.assertEqual(build_archive_views(archive, views, "sequential"), dict.fromkeys(MODELS, 1))
            self.assertTrue((views / "comparisons/sequential/round-001-four.png").is_file())
            self.assertTrue((views / "heatmaps/sequential/qwen-image-3.5/round-001/outside-requested-edit.png").is_file())
            self.assertTrue((views / "publication-assets/VISUAL-ASSET-INDEX.md").is_file())
            self.assertEqual((archive / "original/original.png").read_bytes(), raw)
