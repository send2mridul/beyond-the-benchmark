"""Credential-safe API transports for one native image and one output."""

from dataclasses import dataclass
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


class ProviderError(RuntimeError):
    """Fixed error labels safe for transcripts."""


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


def wavespeed_edit(spec, key, image, fmt, prompt, on_job):
    mime = MIME[fmt]
    ticket = request("POST", f"{WAVESPEED}/media/uploads", key=key, timeout=(10, 25),
                     json={"filename": f"input.{fmt.lower()}", "size": len(image), "content_type": mime}).json()["data"]
    upload = ticket["upload"]
    if upload["method"] != "PUT":
        raise ProviderError("unexpected_upload_method")
    request("PUT", media_url(upload["url"]), headers=upload["headers"], data=image)
    result = request("POST", f'{WAVESPEED}/{spec["model"]}', key=key, timeout=(10, 30),
                     json={"images": [media_url(ticket["download_url"])], "prompt": prompt,
                           "background": "auto", "enable_base64_output": True, **spec["settings"]}).json()
    data = result.get("data", result)
    job = prediction_id(data["id"])
    on_job(job)
    return wavespeed_result(key, job, data)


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
        raise ProviderError(f"http_{exc.code}") from None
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


ADAPTERS = {"wavespeed": wavespeed_edit, "gemini": gemini_edit, "openai": openai_edit}
