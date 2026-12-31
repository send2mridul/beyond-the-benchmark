
"""Verify the public Experiment 002 release without network access."""
import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "verification"
RESULTS = ROOT / "results/v2/gpt-image-2"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_prompts():
    manifest = read(ROOT / "protocols/v2/manifest.json")
    source = ROOT / "fixtures/original.png"
    original = digest(source.read_bytes())
    assert original == manifest["fixture_sha256"]
    audit = rows(AUDIT / "prompt-lineage.csv")
    index = {(r["model"], r["track"], int(r["round"])): r for r in audit}
    assert len(audit) == len(index) == 375
    for track, count in manifest["request_counts_per_model"].items():
        plan = read(ROOT / f"protocols/v2/{track}.json")["rounds"]
        assert len(plan) == count
        for row in plan:
            n = row["round"]
            assert row["prompt"].endswith(manifest["common_preservation"])
            expected = digest(row["prompt"].encode("utf8"))
            for model in manifest["cohort"]:
                receipt = index[model, track, n]
                for name in ("intent", "completed", "frozen", "offline_prepared"):
                    assert receipt[f"{name}_prompt_sha256"] == expected
                assert receipt["terminal_prompt"] == "match"
                assert receipt["original_wire_capture"] == "unavailable"
                parent = row["input_round"]
                assert int(receipt["parent_round"]) == parent
                predecessor = original if not parent else index[model, track, parent]["output_sha256"]
                assert predecessor == receipt["input_sha256"]
    return source, index


def verify_measurements():
    records = read(RESULTS / "measurements.json")["rounds"]
    summary = read(RESULTS / "summary.json")["route"]
    changes = rows(RESULTS / "changed-pixels-counts.csv")
    combined = rows(RESULTS / "matched-combined.csv")
    reverses = rows(RESULTS / "reverse-whole-image.csv")
    assert len(records) == 125 and len({(r["track"], r["round"]) for r in records}) == 125
    assert {r["model"] for r in records} == {"gpt-image-2"}
    assert len(changes) == 100 and len(combined) == 5 and len(reverses) == 10
    for point in changes:
        pixel_count = sum(int(point[f"{side}_total_pixels"]) for side in ("inside", "outside"))
        assert pixel_count == 648 * 1152
        for side in ("inside", "outside"):
            assert float(point[f"{side}_pct"]) == 100 * int(point[f"{side}_changed_pixels"]) / int(point[f"{side}_total_pixels"])
    for side in ("inside", "outside"):
        assert median(float(r[f"{side}_pct"]) for r in changes) == summary[f"{side}_median_pct"]
    assert sum(r["combined_native_qr"] == "True" for r in combined) == summary["native_qr_combined"]
    assert sum(r["chained_native_qr"] == "True" for r in combined) == summary["native_qr_matched_chain"]
    assert sum(float(r["combined_protected_mae"]) < float(r["chained_protected_mae"]) for r in combined) == summary["protected_combined_improved"]
    assert sum(float(r["reverse_full_mae"]) < float(r["forward_full_mae"]) for r in reverses) == summary["reverse_whole_improved"]
    assert sum(r["reverse_native_qr"] == "True" for r in reverses) == summary["reverse_native_qr"]
    sequential = [r for r in records if r["track"] == "sequential"]
    assert sum(r["evaluation"]["qr"]["full_exact"] for r in sequential) == summary["native_qr_sequential"]
    assert min(r["round"] for r in sequential if not r["evaluation"]["qr"]["full_exact"]) == summary["native_qr_first_sequential_fail"]
    seconds = sorted(r["duration_seconds"] for r in records)
    q = (len(seconds) - 1) * 0.95
    p95 = seconds[int(q)] + (seconds[int(q) + 1] - seconds[int(q)]) * (q % 1)
    duration = summary["duration_s"]
    assert (min(seconds), median(seconds), max(seconds)) == (duration["min"], duration["median"], duration["max"])
    assert abs(p95 - duration["p95"]) < 0.00001
    assert sum(Decimal(str(r["cost"]["usd"])) for r in records) == Decimal(summary["token_estimate_usd"])
    return records


def verify(decode=False):
    source, index = verify_prompts()
    records = verify_measurements()
    for record in records:
        r = index["gpt-image-2", record["track"], record["round"]]
        assert record["input_sha256"] == r["input_sha256"]
        assert record["output_sha256"] == r["output_sha256"]
        assert digest(record["prompt"].encode("utf8")) == r["intent_prompt_sha256"]
    for n in (1, 10, 25, 50, 75, 100):
        image = RESULTS / f"round-{n:03d}.png"
        r = next(r for r in records if r["track"] == "sequential" and r["round"] == n)
        assert digest(image.read_bytes()) == r["output_sha256"]
        if decode:
            sys.path.insert(0, str(ROOT))
            from PIL import Image
            from evaluation.regions import ground_truth
            from evaluation.vision import qr_decode

            with Image.open(image) as pil:
                assert qr_decode(pil, ground_truth()["qr"]["expected"])["full"] == r["evaluation"]["qr"]["full"]
    print("Verified canonical fixture, 375 prompt and source-hash records, 125 measurements, and six native milestones.")
    if decode:
        print("Both QR readers reproduced the archived native measurements for all six published milestones.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decode-milestones", action="store_true")
    verify(parser.parse_args().decode_milestones)
