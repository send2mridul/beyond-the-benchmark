"""Credential-safe API transports for one native image and one output."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_CEILING
import base64
import os
import re
import time
from urllib.parse import urlsplit

import requests

OPENAI = "https://api.openai.com/v1"
WAVESPEED = "https://api.wavespeed.ai/api/v3"
GOOGLE = "https://aiplatform.googleapis.com"
MIME = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}


@dataclass
class Generation:
    image: bytes
    usage: dict
    version: str | None = None
    billing: dict | None = None


class ProviderError(RuntimeError):
    """Fixed error labels safe for transcripts."""

    def __init__(self, label, *, diagnostic=None):
        super().__init__(label)
        self.diagnostic = diagnostic


def google_error_diagnostic(exc, key):
    """Keep actionable response details without persisting request headers or credentials."""
    def redact(value):
        text = str(value)
        if key:
            text = text.replace(key, "[credential removed]")
        text = re.sub(r"(?i)\bAIza[\w-]+|Bearer\s+[\w.-]+|[\w.+-]+@[\w.-]+\.[a-z]{2,}",
                      "[credential or address removed]", text)
        text = re.sub(r"(?i)(projects?[/_: ]+|project_number[:= ]+)\d{6,}", r"\1[redacted]", text)
        text = re.sub(r"https?://[^\s\"']+\?[^\s\"']+", "[URL with query removed]", text)
        return text[:2500]

    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", {})
    relevant = ("date", "retry-after", "x-goog-request-id", "x-request-id", "x-ratelimit-limit",
                "x-ratelimit-remaining", "x-ratelimit-reset", "x-ratelimit-limit-requests",
                "x-ratelimit-remaining-requests", "x-ratelimit-reset-requests")
    result = {
        "http_status": exc.code, "status": redact(exc.status) if exc.status else None,
        "message": redact(exc.message) if exc.message else None,
        "response_headers": {name: redact(headers[name]) for name in relevant if name in headers},
        "details": [],
    }
    try:
        body = response.json() if response is not None else None
    except (ValueError, RuntimeError):
        body = None
    if not isinstance(body, dict):
        return result
    error = body.get("error", body)
    if not isinstance(error, dict):
        return result
    allowed_metadata = {"quota_limit", "quota_metric", "quota_limit_value", "quota_location",
                        "quotaLimit", "quotaMetric", "quotaLimitValue", "quotaLocation", "service", "model"}
    for detail in error.get("details") or []:
        if not isinstance(detail, dict):
            continue
        kind = str(detail.get("@type", "")).rsplit(".", 1)[-1]
        fields = {
            "ErrorInfo": ("reason", "domain"),
            "RetryInfo": ("retryDelay",),
            "ResourceInfo": ("resourceType",),
            "Help": (),
        }
        if kind == "QuotaFailure":
            result["details"].append({"type": kind, "violations": [
                {k: redact(v) for k, v in violation.items() if k != "subject" and k in {
                    "description", "quotaMetric", "quotaId", "quotaValue", "futureQuotaValue", "apiService"}}
                for violation in detail.get("violations", []) if isinstance(violation, dict)
            ]})
        elif kind in fields:
            entry = {"type": kind, **{name: redact(detail[name]) for name in fields[kind] if name in detail}}
            metadata = detail.get("metadata", {})
            if kind == "ErrorInfo" and isinstance(metadata, dict):
                entry["metadata"] = {name: redact(metadata[name]) for name in allowed_metadata if name in metadata}
            result["details"].append(entry)
    return result


def credential(name):
    value = os.environ.get(name, "").strip()
    if value or os.name != "nt":
        return value
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            return str(winreg.QueryValueEx(key, name)[0]).strip()
    except FileNotFoundError:
        return ""


def request(method, url, *, key=None, headers=None, timeout=(10, 180), **options):
    with requests.Session() as session:
        session.trust_env = False
        if key:
            headers = {"Authorization": f"Bearer {key}"}
        response = session.request(method, url, headers=headers, allow_redirects=False, timeout=timeout, **options)
    if not 200 <= response.status_code < 300:
        raise ProviderError(f"http_{response.status_code}")
    return response


def balance_wavespeed(key):
    return float(request("GET", f"{WAVESPEED}/balance", key=key, timeout=(10, 20)).json()["data"]["balance"])


def access_openai(model, key):
    value = request("GET", f"{OPENAI}/models/{model}", key=key, timeout=(10, 20)).json()
    if value.get("id") != model:
        raise ProviderError("model_lookup_mismatch")


def sanitize_usage(data):
    """Keep numeric counters and documented image/text modality labels only."""
    if not isinstance(data, dict):
        return {}
    result = {}
    for name, value in data.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z_]{1,70}", name):
            continue
        if type(value) is int and ("token" in name or name in {"width", "height", "image_count"}):
            result[name] = value
        elif name.endswith("_details"):
            if isinstance(value, dict):
                result[name] = sanitize_usage(value)
            elif isinstance(value, list):
                result[name] = [
                    {**sanitize_usage(item), "modality": item["modality"]}
                    for item in value if isinstance(item, dict) and item.get("modality") in {"TEXT", "IMAGE"}
                ]
    return result


def openai_edit(spec, key, image, fmt, prompt, on_job):
    mime = MIME[fmt]
    result = request("POST", f"{OPENAI}/images/edits", key=key,
                     files={"image": (f"input.{fmt.lower()}", image, mime)},
                     data={"model": spec["model"], "prompt": prompt, "n": "1", **spec["settings"]}).json()
    item, = result["data"]
    return Generation(base64.b64decode(item["b64_json"], validate=True), sanitize_usage(result.get("usage")))


def media_url(value):
    uri = urlsplit(value)
    if uri.scheme != "https" or not uri.hostname or uri.username or uri.password:
        raise ProviderError("invalid_https_media_url")
    return value


def usd_micro(value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ProviderError("invalid_usd_amount") from None
    if not amount.is_finite() or amount < 0:
        raise ProviderError("invalid_usd_amount")
    return int((amount * 1_000_000).to_integral_value(rounding=ROUND_CEILING))


def wavespeed_quote(spec, key, payload):
    body = request("POST", f"{WAVESPEED}/model/price", key=key, timeout=(10, 25),
                   json={"model_id": spec["model"], "input": payload}).json()
    data = body.get("data") or {}
    if body.get("code") != 200 or data.get("currency") != "USD" or data.get("model_id") != spec["model"]:
        raise ProviderError("missing_exact_model_usd_quote")
    return {"list_micro_usd": usd_micro(data.get("price")),
            "discounted_micro_usd": usd_micro(data.get("discounted_price"))}


def wavespeed_credit_evidence(key, quote, *, submit_to_download=None):
    """Reconcile a serial job against the quoted charge and the aggregate wallet."""
    evidence = {name: quote[name] for name in ("list_micro_usd", "discounted_micro_usd")}
    evidence["submit_to_download_seconds"] = submit_to_download
    evidence["account_balance_debit_micro_usd"] = None
    available = quote["balance_before_micro_usd"]
    try:
        for wait in (0, 2, 2):
            if wait:
                time.sleep(wait)
            debit = available - usd_micro(balance_wavespeed(key))
            if debit in (evidence["discounted_micro_usd"], evidence["list_micro_usd"]):
                evidence["account_balance_debit_micro_usd"] = debit
                break
    except (ProviderError, requests.RequestException, ValueError, TypeError, KeyError):
        pass
    return evidence


def wavespeed_edit(spec, key, image, fmt, prompt, on_job, *, on_quote=None):
    mime = MIME[fmt]
    ticket = request("POST", f"{WAVESPEED}/media/uploads", key=key, timeout=(10, 25),
                     json={"filename": f"input.{fmt.lower()}", "size": len(image), "content_type": mime}).json()["data"]
    upload = ticket["upload"]
    if upload["method"] != "PUT":
        raise ProviderError("unexpected_upload_method")
    request("PUT", media_url(upload["url"]), headers=upload["headers"], data=image)
    payload = {"images": [media_url(ticket["download_url"])], "prompt": prompt, **spec["settings"]}
    if spec["adapter"] == "wavespeed":
        payload.setdefault("background", "auto")
        payload.setdefault("enable_base64_output", True)
    billing = None
    if spec["adapter"] == "wavespeed-nano-banana" or on_quote is not None:
        billing = wavespeed_quote(spec, key, payload)
        reserved = spec["reserve_micro_usd"]
        if max(billing.values()) > reserved:
            raise ProviderError("live_quote_exceeds_request_reservation")
        available = usd_micro(balance_wavespeed(key))
        if available < reserved:
            raise ProviderError("insufficient_existing_credits")
        billing["balance_before_micro_usd"] = available
        if on_quote is not None:
            on_quote(billing)
    submitted = time.perf_counter()
    result = request("POST", f'{WAVESPEED}/{spec["model"]}', key=key, timeout=(10, 30),
                     json=payload).json()
    data = result.get("data", result)
    job = prediction_id(data["id"])
    on_job(job)
    generation = wavespeed_result(key, job, data)
    if billing is not None:
        generation.billing = wavespeed_credit_evidence(
            key, billing, submit_to_download=round(time.perf_counter() - submitted, 3))
    return generation


def prediction_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[\w-]{1,128}", value, re.ASCII):
        raise ProviderError("invalid_prediction_id")
    return value


def wavespeed_result(key, job, data=None):
    endpoint = f"{WAVESPEED}/predictions/{prediction_id(job)}/result"
    deadline = time.monotonic() + 240
    while data is None or data["status"] in {"created", "processing", "queued", "pending"}:
        if time.monotonic() >= deadline:
            raise ProviderError("poll_timeout")
        if data is not None:
            time.sleep(2)
        result = request("GET", endpoint, key=key, timeout=(10, 15)).json()
        data = result.get("data", result)
    if data["status"] != "completed":
        raise ProviderError("prediction_failed")
    item, = data.get("outputs") or data["output"]
    if item.startswith("https://"):
        raw = request("GET", media_url(item)).content
    else:
        raw = base64.b64decode(item, validate=True)
    return Generation(raw, sanitize_usage(data.get("usage")))


def gemini_edit(spec, key, image, fmt, prompt, on_job):
    from google import genai
    from google.genai import errors, types

    settings = dict(spec["settings"])
    settings.pop("free_only", None)
    try:
        with genai.Client(enterprise=True, api_key=key, http_options=types.HttpOptions(
                base_url=GOOGLE, api_version="v1", timeout=180_000,
                retry_options=types.HttpRetryOptions(attempts=1),
                client_args={"follow_redirects": False, "trust_env": False})) as client:
            result = client.models.generate_content(
                model=spec["model"],
                contents=[types.Part.from_bytes(data=image, mime_type=MIME[fmt]), prompt],
                config=types.GenerateContentConfig(candidate_count=1, response_modalities=["TEXT", "IMAGE"],
                                                   image_config=types.ImageConfig(**settings)))
    except errors.APIError as exc:
        raise ProviderError(f"http_{exc.code}", diagnostic=google_error_diagnostic(exc, key)) from None
    usage = result.usage_metadata
    version = result.model_version
    if not version or not re.fullmatch(r"[\w.-]{1,100}", version, re.ASCII) or key in version:
        version = None
    valid_parts = [
        part.inline_data.data for candidate in (result.candidates or []) if candidate.content
        for part in (candidate.content.parts or []) if not part.thought and part.inline_data and part.inline_data.data
    ]
    if len(valid_parts) != 1:
        raise ProviderError("expected_one_image")
    return Generation(valid_parts[0], sanitize_usage(
        usage.model_dump(mode="json", exclude_none=True) if usage else {}), version)


ADAPTERS = {"wavespeed": wavespeed_edit, "wavespeed-nano-banana": wavespeed_edit,
            "gemini": gemini_edit, "openai": openai_edit}
