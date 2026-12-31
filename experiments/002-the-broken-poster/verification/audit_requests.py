
"""Audit private v2 records and replay serializers without sending a request."""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
from email.parser import BytesParser
from email.policy import default
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch


TRACKS = {"sequential": ("sequential", 100), "combined": ("combined-edits", 5),
          "reversible": ("reversible-edits", 20)}
DUMMY_URL = "https://offline.invalid/image"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def digest(value):
    return sha256(value).hexdigest()


def document_hash(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf8"))


def multipart(prepared):
    msg = BytesParser(policy=default).parsebytes(
        f"Content-Type: {prepared.headers['Content-Type']}\r\n\r\n".encode("ascii") + prepared.body
    )
    return {p.get_param("name", header="content-disposition"): p.get_payload(decode=True)
            for p in msg.iter_parts()}


def replay(spec, prompt, source, fmt):
    import requests
    from providers import transport

    out = {}
    dummy = "QQ=="
    routes = transport.WAVESPEED
    target = (transport.OPENAI + "/images/edits" if spec["adapter"] == "openai"
              else f"{routes}/{spec['model']}")

    def body(prepared):
        return json.loads(prepared.body)

    def intercept(session, prepared, **kwargs):
        url, method = prepared.url, prepared.method
        if (method, url) == ("POST", target):
            if spec["adapter"] == "openai":
                parts = multipart(prepared)
                out["prompt"] = parts.pop("prompt")
                out["image"] = digest(parts.pop("image"))
                out["fields"] = {k: v.decode("utf8") for k, v in parts.items()}
                result = {"data": [{"b64_json": dummy}]}
            else:
                fields = body(prepared)
                out["prompt"] = fields.pop("prompt").encode("utf8")
                out["references"] = fields.pop("images")
                out["fields"] = fields
                result = {"data": {"id": "offline-fixture", "status": "completed", "outputs": [dummy]}}
        elif (method, url) == ("POST", routes + "/media/uploads"):
            result = {"data": {"upload": {"method": "PUT", "url": DUMMY_URL, "headers": {}},
                               "download_url": DUMMY_URL}}
        elif (method, url) == ("PUT", DUMMY_URL):
            out["image"] = digest(prepared.body)
            result = {}
        elif (method, url) == ("POST", routes + "/model/price"):
            out["quote_prompt"] = body(prepared)["input"]["prompt"].encode("utf8")
            result = {"code": 200, "data": {"currency": "USD", "model_id": spec["model"],
                                           "price": 0.02, "discounted_price": 0.02}}
        elif (method, url) == ("GET", routes + "/balance"):
            result = {"data": {"balance": 0.98 if "prompt" in out else 1.0}}
        else:
            raise AssertionError("Unexpected destination in offline test")
        response = requests.Response()
        response.status_code = 200
        response._content = json.dumps(result).encode("utf8")
        response.url = url
        response.request = prepared
        response.headers["Content-Type"] = "application/json"
        return response

    with patch.object(requests.Session, "send", intercept):
        if spec["adapter"] == "openai":
            transport.openai_edit(spec, "offline-fixture", source, fmt, prompt, lambda job: None)
            expected_fields = {"model": spec["model"], "n": "1", **spec["settings"]}
        else:
            transport.wavespeed_edit(spec, "offline-fixture", source, fmt, prompt, lambda job: None,
                                     on_quote=lambda quote: None)
            expected_fields = dict(spec["settings"])
            if spec["adapter"] == "wavespeed":
                expected_fields.update(background="auto", enable_base64_output=True)
            assert out["references"] == [DUMMY_URL]
            assert out["quote_prompt"] == prompt.encode("utf8")
    return out, expected_fields


def archived_log_prompts(archive, track, model):
    lines = {}
    for log in sorted((archive / "terminal" / track / model).glob("*.txt")):
        for line in log.read_text(encoding="utf-8-sig").splitlines():
            match = re.search(r"\bround (\d+) \| budget reserved \| (.*)$", line)
            if match:
                lines.setdefault(int(match[1]), set()).add(match[2].encode("utf8"))
    return lines


def audit(exp, archive):
    from PIL import Image

    spec_index = {x["slug"]: x for x in read(exp/"providers/registry.json")["models"]}
    manifest = read(exp/"protocols/v2/manifest.json")
    original = exp/"fixtures/original.png"
    original_hash = digest(original.read_bytes())
    assert original_hash == manifest["fixture_sha256"]
    records = []
    for track, (folder, count) in TRACKS.items():
        plan = read(exp/f"protocols/v2/{track}.json")["rounds"]
        assert [x["round"] for x in plan] == list(range(1, count + 1))
        for model in manifest["cohort"]:
            spec = spec_index[model]
            root = archive/folder/model
            logged = archived_log_prompts(archive,track,model)
            assert len(list(root.glob("round-*/intent.json"))) == count
            last_save = None
            outputs = {0: original}
            for proposed in plan:
                n = proposed["round"]
                slot = root/f"round-{n:03d}"
                intent, saved = (read(slot/f"{name}.json") for name in ("intent", "result"))
                requested_at = datetime.fromisoformat(intent["timestamp_utc"])
                saved_at = datetime.fromisoformat(saved["saved_at_utc"])
                ordered = (last_save is None or requested_at >= last_save) and requested_at <= saved_at
                last_save = saved_at
                parent = (n-1 if track=="sequential" or (track=="reversible" and n%2==0) else 0)
                asset = outputs[parent].read_bytes()
                image_hash = digest(asset)
                result_path = slot/saved["output"]
                assert result_path.parent == slot, "Invalid output filename"
                result_hash = digest(result_path.read_bytes())
                outputs[n] = result_path
                with Image.open(BytesIO(asset)) as image:
                    fmt = image.format
                    image_dim = list(image.size)
                with Image.open(result_path) as image:
                    result_dim = list(image.size)
                pre, done = (x["prompt"].encode("utf8") for x in (intent,saved))
                known = proposed["prompt"].encode("utf8")
                prepared, expected = replay(spec,intent["prompt"],asset,fmt)
                records.append({
                    "model":model,"track":track,"round":n,"parent_round":parent,
                    "intent_prompt_sha256":digest(pre),"completed_prompt_sha256":digest(done),
                    "frozen_prompt_sha256":digest(known),"offline_prepared_prompt_sha256":digest(prepared["prompt"]),
                    "prompt_bytes_utf8":len(pre),"prompt_records_match":pre==done==known,
                    "preservation_exact":intent["prompt"].endswith(manifest["common_preservation"])
                        and intent["prompt"].count(manifest["common_preservation"])==1,
                    "input_sha256":image_hash,"output_sha256":result_hash,
                    "lineage_match":intent["input_round"]==saved["input_round"]==proposed["input_round"]==parent
                        and intent["input_sha256"]==saved["input_sha256"]==image_hash
                        and saved["output_sha256"]==result_hash
                        and intent["input_dimensions"]==saved["input_dimensions"]==image_dim
                        and saved["dimensions"]==result_dim,
                    "protocol_order_match":ordered and all(
                        x["round"]==n and x["experiment_type"]==folder and x["model"]==model
                        and x["exact_model"]==spec["model"] and x["version"]=="v2"
                        and x["protocol_sha256"]==document_hash(plan) and x["registry_sha256"]==document_hash(spec)
                        and x["options"]=={**spec["settings"],"edited_regions":proposed["allowed_edit_regions"]}
                        for x in (intent,saved)
                    ),
                    "offline_prepared_request_match":prepared["prompt"]==pre and prepared["image"]==image_hash
                        and prepared["fields"]==expected,
                    "terminal_prompt":("unavailable" if n not in logged else "match" if logged[n]=={pre} else "mismatch"),
                    "original_wire_capture":"unavailable",
                })
    groups=defaultdict(list)
    for row in records:
        groups[row["track"],row["round"]].append(row)
    comparison_cols=("prompt_records_match","preservation_exact","lineage_match","protocol_order_match",
                     "offline_prepared_request_match")
    aggregate={}
    for track in TRACKS:
        these=[r for r in records if r["track"]==track]
        matched=sum(len(g)==3 and len({r["intent_prompt_sha256"] for r in g})==1
                    for (t,_),g in groups.items() if t==track)
        aggregate[track]={"matched_three_route_slots":matched,
                          "mismatched_three_route_slots":TRACKS[track][1]-matched,
                          "expected_request_count":len(these),
                          **{c:sum(r[c] for r in these) for c in comparison_cols},
                          "terminal_prompt_matches":sum(r["terminal_prompt"]=="match" for r in these),
                          "terminal_prompt_mismatches":sum(r["terminal_prompt"]=="mismatch" for r in these),
                          "original_wire_body_available":0,
                          "original_wire_body_unverifiable":len(these),
                          "origin_input_count":sum(r["parent_round"]==0 for r in these)}
    return records,{"original_sha256":original_hash,"counts":aggregate,
                    "common_preservation":manifest["common_preservation"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment",type=Path,default=Path.cwd())
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    sys.path.insert(0,str(args.experiment.resolve()))
    records,summary=audit(args.experiment,args.archive)
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"prompt-lineage-summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    with (args.out/"prompt-lineage.csv").open("w",encoding="utf8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(json.dumps(summary))
    fields=("prompt_records_match","preservation_exact","lineage_match","protocol_order_match",
            "offline_prepared_request_match")
    return int(any(not r[f] for r in records for f in fields) or
               any(r["terminal_prompt"]=="mismatch" for r in records) or
               any(t["mismatched_three_route_slots"] for t in summary["counts"].values()))

if __name__=="__main__":
    raise SystemExit(main())
