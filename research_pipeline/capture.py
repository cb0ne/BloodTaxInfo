"""Capture a declared set of public JSON responses into a private directory."""

import hashlib
import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPOSITORY = Path(__file__).resolve().parents[1]
USER_AGENT = "BloodTaxResearch/1.0 (+https://bloodtax.info/research/cost-of-keeping-up/)"
MAX_BYTES = 32 * 1024 * 1024
IDENTIFIER = re.compile(r"[a-z][a-z0-9_-]{0,79}", re.ASCII)


def load_json(path):
    return json.loads(path.read_bytes(), parse_constant=reject_nonfinite)


def reject_nonfinite(value):
    raise ValueError(f"Nonfinite JSON value: {value}")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def require_identifier(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"Invalid identifier: {value!r}")
    return value


def checked_url(url, hosts):
    parts = urlsplit(url)
    if (
        parts.scheme != "https" or parts.hostname not in hosts
        or parts.username is not None or parts.password is not None
        or parts.port not in (None, 443) or parts.fragment
    ):
        raise ValueError("Use a public HTTPS URL on a declared host, without credentials or fragments")
    return parts


class RestrictedRedirect(HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts

    def redirect_request(self, request, file, code, message, headers, url):
        checked_url(url, self.hosts)
        return super().redirect_request(request, file, code, message, headers, url)


def request_plan(plan):
    hosts = plan["hosts"]
    if not isinstance(hosts, list) or not hosts or any(
        not isinstance(host, str) or not re.fullmatch(r"[a-z0-9.-]+", host)
        or "." not in host or host.startswith(".") or host.endswith(".")
        for host in hosts
    ):
        raise ValueError("Declare the exact public PPO hostnames in hosts")
    requests = plan["requests"]
    if not isinstance(requests, list) or not requests:
        raise ValueError("The plan must specify public requests")
    seen = set()
    urls = set()
    rows = []
    for entry in requests:
        key = require_identifier(entry["id"])
        if key in seen:
            raise ValueError(f"Duplicate request ID: {key}")
        seen.add(key)
        parts = checked_url(entry["url"], hosts)
        if parts.query:
            raise ValueError("Declare query parameters under params so they are recorded explicitly")
        params = entry.get("params", {})
        if not isinstance(params, dict) or any(
            not isinstance(value, str)
            and (not isinstance(value, list) or not all(isinstance(item, str) for item in value))
            for value in params.values()
        ):
            raise ValueError("Query values must be strings or lists of strings")
        url = urlunsplit(parts._replace(query=urlencode(params, doseq=True)))
        if url in urls:
            raise ValueError(f"Duplicate request URL for {key}")
        urls.add(url)
        rows.append({"id": key, "url": url, "params": params})
    return set(hosts), rows


def capture(plan, output, *, delay=2.0):
    output = output.resolve()
    if output.is_relative_to(REPOSITORY):
        raise ValueError("Store raw captures outside the public checkout")
    if not math.isfinite(delay) or delay < 1:
        raise ValueError("Keep at least one second between requests")
    hosts, requests = request_plan(plan)
    if output.exists():
        saved = read_archive(output)[0]
        if saved["requests"] != requests:
            raise ValueError("Use a new output directory for a changed request plan")
        return saved, False

    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    opener = build_opener(RestrictedRedirect(hosts))
    responses = []
    with TemporaryDirectory(prefix=".ppo-", dir=output.parent) as temporary:
        stage = Path(temporary) / "capture"
        stage.mkdir(mode=0o700)
        for index, record in enumerate(requests):
            if index:
                time.sleep(delay)
            request = Request(record["url"], headers={"Accept": "application/json", "User-Agent": USER_AGENT})
            with opener.open(request, timeout=30) as response:
                checked_url(response.url, hosts)
                raw = response.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    raise ValueError(f"{record['id']}: response exceeds {MAX_BYTES} bytes")
                final_url = response.url
            json.loads(raw, parse_constant=reject_nonfinite)
            (stage / (record["id"] + ".json")).write_bytes(raw)
            responses.append({
                "id": record["id"],
                "final_url": final_url,
                "retrieved_at": timestamp(),
                "sha256": digest(raw),
            })
        manifest = {"archive_version": 1, "requests": requests, "responses": responses}
        write_json(stage / "manifest.json", manifest)
        stage.rename(output)
    return manifest, True


def read_archive(directory):
    manifest = load_json(directory / "manifest.json")
    if manifest["archive_version"] != 1:
        raise ValueError("Unsupported archive version")
    requests = {row["id"]: row for row in manifest["requests"]}
    payloads = {}
    for record in manifest["responses"]:
        key = require_identifier(record["id"])
        if key not in requests or key in payloads:
            raise ValueError(f"Unmatched or duplicate response: {key}")
        raw = (directory / (key + ".json")).read_bytes()
        if digest(raw) != record["sha256"]:
            raise ValueError(f"Archive checksum mismatch: {key}")
        payloads[key] = json.loads(raw, parse_constant=reject_nonfinite)
    if payloads.keys() != requests.keys() or len(requests) != len(manifest["requests"]):
        raise ValueError("Capture requests and responses do not match")
    return manifest, payloads
