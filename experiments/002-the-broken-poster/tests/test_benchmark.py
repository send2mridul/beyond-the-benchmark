"""Offline coverage for public archives, new model registration and the live gate."""

from contextlib import redirect_stdout
import base64
from io import BytesIO, StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import benchmark as b
from benchmark_cli import command_line, validate_rows
from evaluation.archive_views import build_archive_views
from evaluation.artifacts import RoundStore
from evaluation.archive_views import prior_image
from evaluation.regions import ORIGINAL, sha256, verify_original
from providers.transport import Generation, ProviderError, google_error_diagnostic, wavespeed_edit
from run_evidence import record_terminal, render_transcripts


class BenchmarkTests(unittest.TestCase):
    def test_formal_cap_releases_settled_holds_and_keeps_unknown_ones(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "budget.sqlite3"
            budget = dict(maximum=100, cap=140, total_cap=140, per_model_limit=3, total_limit=3,
                          release_settled=True)
            b.reserve_budget(ledger, "fixture", "combined", 1, **budget)
            b.settle(ledger, "fixture", "combined", 1, 40)
            b.reserve_budget(ledger, "fixture", "combined", 2, **budget)
            with self.assertRaisesRegex(ProviderError, "budget_or_request_limit"):
                b.reserve_budget(ledger, "fixture", "combined", 3, **budget)

    def test_evidence_uses_actual_input_and_renders_sanitized_terminal_output(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(StringIO()):
            root = Path(directory)
            with record_terminal(root, "fixture", "reversible"):
                print("Local evidence test")
                print("Bearer mock-token-must-be-hidden")
            path, = (root / "terminal").rglob("*.txt")
            self.assertIn("Local evidence test", path.read_text(encoding="utf-8"))
            self.assertNotIn("mock-token", path.read_text(encoding="utf-8"))
            self.assertEqual(len(render_transcripts(root / "terminal", root / "renders")), 1)
            original = Image.new("RGB", (5, 8), "white")
            before, after = BytesIO(), BytesIO()
            original.save(before, "PNG")
            Image.new("RGB", original.size, "black").save(after, "PNG")
            store = RoundStore(root, "reversible-edits", "fixture")
            store.reserve(1, exact_model="fixture", prompt="Test", input_bytes=before.getvalue(), predecessor=0)
            store.save_output(1, after.getvalue(), model_version=None, duration=0, usage={}, estimated_cost=None)
            self.assertIs(prior_image(store, 0, original), original)
            self.assertEqual(prior_image(store, 1, original).getpixel((0, 0)), (0, 0, 0))

    def test_wavespeed_nano_uses_exact_settings_and_enforces_quote(self):
        from types import SimpleNamespace

        spec = b.registry()[b.WAVESPEED_NANO]
        self.assertEqual(b.document_hash(spec), b.WAVESPEED_NANO_PILOT_DIGEST)
        self.assertNotIn(b.WAVESPEED_NANO, b.PILOT_MODELS)
        self.assertNotEqual(b.archive_root(b.PILOT, b.WAVESPEED_NANO), b.archive_root(b.PILOT))
        raw = ORIGINAL.read_bytes()
        job_ids = []
        sent = []

        def mock_request(method, url, **kwargs):
            sent.append((method, url, kwargs))
            if url.endswith("/media/uploads"):
                data = {"data": {"upload": {"url": "https://example.test/upload", "method": "PUT", "headers": {}},
                                 "download_url": "https://example.test/source"}}
            elif url.endswith("/model/price"):
                data = {"code": 200, "data": {"model_id": spec["model"], "currency": "USD",
                                             "price": list_price, "discounted_price": discounted}}
            elif url.endswith("/google/nano-banana-2/edit"):
                data = {"data": {"id": "fixture-job", "status": "completed",
                                 "outputs": [base64.b64encode(raw).decode("ascii")]}}
            else:
                self.assertEqual(method, "PUT")
                self.assertEqual(kwargs["data"], raw)
                data = {}
            return SimpleNamespace(json=lambda: data)

        list_price, discounted = 0.07, 0.063
        with (patch("providers.transport.request", side_effect=mock_request),
              patch("providers.transport.balance_wavespeed", side_effect=[6.42, 6.357])):
            result = wavespeed_edit(spec, "fake-token", raw, "PNG", "Pilot fixture", job_ids.append)
        self.assertEqual(result.image, raw)
        self.assertEqual(job_ids, ["fixture-job"])
        self.assertEqual(result.billing["account_balance_debit_micro_usd"], 63_000)
        self.assertEqual(sent[-1][2]["json"], {"images": ["https://example.test/source"], "prompt": "Pilot fixture",
                                              **spec["settings"]})
        self.assertEqual(sent[-2][2]["json"]["input"], sent[-1][2]["json"])
        sent.clear()
        list_price, discounted = 0.11, 0.11
        with patch("providers.transport.request", side_effect=mock_request):
            with self.assertRaisesRegex(ProviderError, "live_quote_exceeds_request_reservation"):
                wavespeed_edit(spec, "fake-token", raw, "PNG", "Pilot fixture", job_ids.append)
        self.assertEqual(len(sent), 3)
        self.assertTrue(sent[-1][1].endswith("/model/price"))

    def test_google_error_diagnostic_retains_retry_reason_without_credentials(self):
        from types import SimpleNamespace

        response = SimpleNamespace(headers={"retry-after": "32", "x-goog-request-id": "test-request",
                                            "authorization": "Bearer test-key"}, json=lambda: {"error": {"details": [
            {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "32s"},
            {"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "RATE_LIMIT_EXCEEDED",
             "metadata": {"consumer": "projects/123456789", "quota_limit": "GenerateImagesPerMinute"}},
            {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [
                {"subject": "project_number:123456789", "description": "Retry the image request later."}]}]}})
        exc = SimpleNamespace(code=429, status="RESOURCE_EXHAUSTED",
                              message="Quota for project_number:123456789; key test-key", response=response)
        data = google_error_diagnostic(exc, "test-key")
        self.assertEqual(data["response_headers"], {"retry-after": "32", "x-goog-request-id": "test-request"})
        self.assertEqual(data["details"][0]["retryDelay"], "32s")
        self.assertEqual(data["details"][1]["reason"], "RATE_LIMIT_EXCEEDED")
        self.assertNotIn("123456789", json.dumps(data))
        self.assertNotIn("test-key", json.dumps(data))

    def test_draft_tracks_and_independent_inputs(self):
        for track, count in (("sequential",100), ("combined",5), ("reversible",20)):
            rows = b.protocol_rows("v1", track)
            validate_rows(rows, count)
            if track == "combined":
                self.assertTrue(all(row["input_round"] == 0 for row in rows))
            if track == "reversible":
                self.assertEqual([row["input_round"] for row in rows], [
                    parent for n in range(1, 21, 2) for parent in (0, n)])
        with patch("benchmark_cli.run_model") as run, redirect_stdout(StringIO()):
            self.assertEqual(command_line(["pilot","--all"]), 0)
            self.assertEqual(command_line(["run","--model","qwen-image-3.5","--live"]), 1)
            run.assert_not_called()

    def test_budget_is_persistent_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "budget.sqlite3"
            caps = dict(maximum=20_000, cap=60_000, total_cap=60_000, per_model_limit=3, total_limit=3)
            for number in (1, 2, 3):
                b.reserve_budget(path,"test-provider","sequential",number,**caps)
                if number == 1:
                    with self.assertRaisesRegex(ProviderError,"already_dispatched"):
                        b.reserve_budget(path,"test-provider","sequential",number,**caps)
            with self.assertRaisesRegex(ProviderError,"budget_or_request_limit"):
                b.reserve_budget(path,"test-provider","sequential",4,**caps)

    def test_ambiguous_request_is_not_resubmitted(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(StringIO()):
            root = Path(directory)
            rows = b.protocol_rows(b.PILOT,"sequential")
            spec = b.registry()["qwen-image-3.5"]
            with patch.object(b,"provider_preflight",return_value="mock"), patch.dict(b.ADAPTERS, {"wavespeed": self.failed}):
                with self.assertRaisesRegex(ProviderError,"http_429"):
                    b.run_model(spec,b.PILOT,"sequential",rows,root,pilot_live=True)
                with self.assertRaisesRegex(ProviderError,"unresolved_round_resume_only"):
                    b.run_model(spec,b.PILOT,"sequential",rows,root,pilot_live=True)
            stop = root / "sequential/qwen-image-3.5/round-001/stop.json"
            self.assertFalse(json.loads(stop.read_bytes())["automatic_resubmission"])
            self.assertFalse(stop.parent.parent.joinpath("round-002").exists())

    @staticmethod
    def failed(*args):
        raise ProviderError("http_429")

    def test_fourth_provider_loads_historical_results_and_only_runs_new_model(self):
        png = ORIGINAL.read_bytes()
        original_hash = verify_original()["sha256"]
        original_prompts = b.document_hash(b.protocol_rows(b.PILOT, "sequential"))
        registered = b.registry()
        cohort = [registered[slug] for slug in b.PILOT_MODELS]
        mock = {**cohort[0], "slug":"mock-fourth", "name":"Fourth (offline mock)", "model":"test-fixture",
                "adapter":"mock", "reserve_micro_usd":0, "cap_micro_usd":0}
        calls = []
        def generate(spec, key, image, fmt, prompt, on_job):
            self.assertEqual(spec["slug"],"mock-fourth")
            calls.append((prompt,sha256(image)))
            return Generation(png,{},None)
        row = b.protocol_rows(b.PILOT, "sequential")[0]
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(StringIO()):
            root = Path(directory)
            public, workspace = root/"published", root/"work"
            proposed = {"schema":1,"models":[*cohort,mock]}
            registration = root/"registry.json"
            registration.write_text(json.dumps(proposed),encoding="utf-8")
            models = list(b.registry(registration).values())
            manifest = {"fixture_sha256":original_hash,"models":{}}
            original_files = {}
            for spec in cohort:
                local = RoundStore(root/"old","sequential",spec["slug"])
                local.reserve(1,exact_model=spec["model"],prompt=row["prompt"],input_bytes=png,
                              options={"edited_regions":row["allowed_edit_regions"]})
                file = local.save_output(1,png,model_version=None,duration=0,usage={},estimated_cost=0)
                dst = public/spec["slug"]
                dst.mkdir(parents=True)
                path = dst/file.name
                path.write_bytes(file.read_bytes())
                original_files[path] = sha256(path.read_bytes())
                (dst/"round-001.json").write_text(json.dumps({"generation":local.completed(1),
                    "automatic":{},"human_review":{"status":"reviewed"}}),encoding="utf-8")
                manifest["models"][spec["slug"]]=[1]
            (public/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
            b.import_publication(public,workspace,"sequential")
            grant = dict(maximum=0,cap=0,total_cap=0,per_model_limit=1,total_limit=1)
            with patch.object(b,"provider_preflight",return_value="mock"), patch.dict(b.ADAPTERS,{"mock":generate}):
                b.run_model(mock,"offline-test","sequential",[row],workspace,authorization=grant)
                b.run_model(mock,"offline-test","sequential",[row],workspace,authorization=grant)
            self.assertEqual(calls,[(row["prompt"],original_hash)])
            b.import_publication(public,workspace,"sequential")
            self.assertEqual(original_files,{p:sha256(p.read_bytes()) for p in original_files})
            self.assertEqual(original_prompts,b.document_hash(b.protocol_rows(b.PILOT,"sequential")))
            with patch.object(b,"provider_preflight",side_effect=AssertionError("Offline only")):
                result=b.evaluate_model(mock,"offline-test","sequential",workspace,root/"metrics")
            self.assertEqual(result[0]["generation"]["output_sha256"],original_hash)
            with patch("evaluation.archive_views.visual_metrics",
                       side_effect=lambda a,z,t,exclude=(): ({}, __import__("numpy").zeros((a.height,a.width)), None)):
                status=build_archive_views(workspace,root/"views","sequential",models=models)
            self.assertEqual(list(status.values()),[1,1,1,1])
            self.assertTrue(any((root/"views").rglob("round-001-4-models.png")))
