"""Crash-aware storage for a future runner. This module makes no API calls."""
from datetime import datetime, timezone
from io import BytesIO
import json
import os
from pathlib import Path
import re
import tempfile

from PIL import Image

from .regions import sha256

FORMATS = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp", "AVIF": ".avif"}
MODELS = ("qwen-image-3.5", "nano-banana-2", "gpt-image-2")
RUN_TYPES = ("sequential", "combined-edits", "reversible-edits")


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def immutable_write(path, payload):
    """Publish a complete file atomically and refuse to overwrite an existing artifact."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".partial-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        os.unlink(temporary)


def save_json(path, data):
    immutable_write(path, (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class RoundStore:
    """One store per run ID. Unresolved rounds require reconciliation, never resubmission."""

    def __init__(self, root, kind, model):
        if kind not in RUN_TYPES or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,79}", model):
            raise ValueError("Unknown experiment track or model.")
        self.kind, self.model = kind, model
        self.root = Path(root) / kind / model

    def path_for(self, number):
        if type(number) is not int or number < 1:
            raise ValueError("Round numbers begin at one.")
        return self.root / f"round-{number:03}"

    def state(self, number):
        path = self.path_for(number)
        if not path.exists():
            return "unstarted"
        if (path / "result.json").exists():
            self.completed(number)
            return "complete"
        return "needs_reconciliation"

    def reserve(self, number, *, exact_model, prompt, input_bytes, options=None, predecessor=None, context=None):
        directory = self.path_for(number)
        if not exact_model.strip() or not prompt.strip():
            raise ValueError("Supply the exact model ID and a nonempty editing prompt.")
        input_hash = sha256(input_bytes)
        parent = number - 1 if predecessor is None else predecessor
        if not 0 <= parent < number:
            raise ValueError("A round must use the original or an earlier completed round.")
        if parent and self.completed(parent)["output_sha256"] != input_hash:
            raise ValueError("Input bytes do not match the previous completed round.")
        directory.mkdir(parents=True, exist_ok=False)
        with Image.open(BytesIO(input_bytes)) as source:
            input_dimensions = list(source.size)
        save_json(directory / "intent.json", {
            **(context or {}),
            "model": self.model, "exact_model": exact_model, "experiment_type": self.kind,
            "round": number, "prompt": prompt, "input_sha256": input_hash,
            "input_round": parent, "input_dimensions": input_dimensions,
            "timestamp_utc": utc_now(), "options": options or {},
        })
        return directory

    def record_provider_job(self, number, job_id):
        path = self.path_for(number)
        intent = read_json(path / "intent.json")
        if not isinstance(job_id, str) or not job_id or not all(c.isalnum() or c in "-_" for c in job_id):
            raise ValueError("Use a provider job ID, without a URL or secret.")
        save_json(path / "provider_job.json", {"provider_job_id": job_id, "round": intent["round"]})

    def save_output(self, number, payload, *, model_version, duration, usage, estimated_cost):
        directory = self.path_for(number)
        intent = read_json(directory / "intent.json")
        with Image.open(BytesIO(payload)) as im:
            suffix, dimensions = FORMATS[im.format], list(im.size)
            im.verify()
        filename = f"round-{number:03}{suffix}"
        path = directory / filename
        if path.is_file():
            if path.read_bytes() != payload:
                raise ValueError("Recovery bytes differ from the archived output.")
        else:
            immutable_write(path, payload)
        save_json(directory / "result.json", {
            **intent, "output": filename, "output_sha256": sha256(payload), "dimensions": dimensions,
            "model_version": model_version, "generation_duration_seconds": duration,
            "saved_at_utc": utc_now(), "usage": usage, "estimated_cost": estimated_cost,
        })
        return path

    def save_evaluation(self, number, automated):
        self.completed(number)
        save_json(self.path_for(number) / "evaluation.json", automated)

    def save_review(self, number, review):
        self.completed(number)
        save_json(self.path_for(number) / "human-review.json", review)

    def completed(self, number):
        directory = self.path_for(number)
        record = read_json(directory / "result.json")
        filename = record["output"]
        if Path(filename).name != filename or sha256((directory / filename).read_bytes()) != record["output_sha256"]:
            raise ValueError("Archived round integrity check failed.")
        if record["round"] != number or record["model"] != self.model or record["experiment_type"] != self.kind:
            raise ValueError("Round manifest has inconsistent identifiers.")
        return record

    def verify_chain(self, initial_sha256):
        if not self.root.exists():
            return []
        states = []
        hashes = {0: initial_sha256}
        for index, directory in enumerate(sorted(self.root.glob("round-*"), key=lambda p: int(p.name.split("-")[1])), 1):
            if directory != self.path_for(index):
                raise ValueError("A round is missing or incorrectly numbered.")
            state = self.state(index)
            try:
                intent = read_json(directory / "intent.json")
            except FileNotFoundError:
                if state != "needs_reconciliation" or index != len(list(self.root.glob("round-*"))):
                    raise ValueError("An earlier round is missing its intent.") from None
                states.append(state)
                break
            parent = intent.get("input_round", index - 1)
            if hashes.get(parent) != intent["input_sha256"]:
                raise ValueError("Archived input chain is broken.")
            states.append(state)
            if state == "complete":
                result = self.completed(index)
                if any(result.get(key) != value for key, value in intent.items()):
                    raise ValueError("Completion metadata disagrees with archived intent.")
                hashes[index] = result["output_sha256"]
        return states
