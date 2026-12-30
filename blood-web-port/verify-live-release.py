"""Verify public Pages responses against the exact previously built artifact."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import PurePosixPath
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


REQUIRED = {"index.html", "404.html", "CNAME", "site.css", "rss.xml",
            "sitemap-index.xml", "sitemap-0.xml", "robots.txt"}


def public_path(file):
    p = PurePosixPath(file)
    if p.is_absolute() or str(p) != file or not p.parts or any(
            x in {".", ".."} or "\\" in x for x in p.parts):
        raise ValueError("Invalid artifact path")
    url = "/" + quote(file, safe="/")
    return url[:-len("index.html")] if url.endswith("/index.html") else url


def probes(manifest):
    if manifest.get("version") != 1 or not isinstance(manifest.get("entries"), list):
        raise ValueError("Invalid manifest version or entries")
    checks, seen, names = [], set(), set()
    for item in manifest["entries"]:
        file, size, digest = item["file"], item["size"], item["sha256"]
        route = public_path(file)
        if route in seen or type(size) is not int or size < 0 or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Invalid or duplicate manifest entry")
        seen.add(route)
        names.add(file)
        checks.append((route, size, digest, route))
    if not REQUIRED <= names:
        raise ValueError("Manifest omits required production files")
    draft_paths = manifest.get("draft_paths")
    if not isinstance(draft_paths, list) or len(set(draft_paths)) != len(draft_paths):
        raise ValueError("Invalid draft probes")
    for i, route in enumerate(draft_paths, 1):
        if not re.fullmatch(r"/writing/[a-zA-Z0-9_.-]+/", route) or ".." in route or route in seen:
            raise ValueError("Invalid draft probe")
        # Never include draft path in stdout/stderr, including HTTP failures.
        checks.append((route, None, None, f"draft probe {i}"))
    fingerprint = hashlib.sha256(json.dumps(manifest["entries"], sort_keys=True).encode()).hexdigest()[:20]
    missing = f"/writing/release-verification-missing-{fingerprint}/"
    if missing in seen or missing in draft_paths:
        raise ValueError("Unknown route probe collision")
    checks.append((missing, None, None, "unknown route probe"))
    return checks


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check_one(base, probe, timeout):
    route, size, expected, label = probe
    opener = build_opener(NoRedirect())
    req = Request(base + route, headers={"Accept-Encoding": "identity", "Cache-Control": "no-cache",
                                          "User-Agent": "raquezha-release-integrity/1"})
    try:
        with opener.open(req, timeout=timeout) as response:
            if size is None:
                return f"{label}: expected HTTP 404, got {response.status}"
            if response.status != 200:
                return f"{label}: expected HTTP 200, got {response.status}"
            # Bound unexpected content and hash the actual body, not server headers.
            data = response.read(size + 1)
            if len(data) != size or hashlib.sha256(data).hexdigest() != expected:
                return f"{label}: response bytes differ from deployment artifact"
    except HTTPError as exc:
        status = exc.code
        exc.close()
        if size is None and status == 404:
            return None
        return f"{label}: expected HTTP {404 if size is None else 200}, got {status}"
    except (URLError, OSError, TimeoutError, ValueError) as exc:
        return f"{label}: transport failure ({type(exc).__name__})"
    return None


def verify(base, manifest, delays=(5, 15, 30), timeout=10, workers=8, sleeper=time.sleep):
    all_probes = probes(manifest)
    remaining = list(all_probes)
    for attempt, delay in enumerate((0, *delays), 1):
        if delay:
            sleeper(delay)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda probe: check_one(base, probe, timeout), remaining))
        failures = [(probe, error) for probe, error in zip(remaining, results) if error]
        if not failures:
            print(f"Live release verified: {len(manifest['entries'])} exact public files; "
                  f"{len(all_probes)-len(manifest['entries'])} negative route probes.")
            return True
        print(f"Live verification attempt {attempt}: {len(failures)} pending checks.", flush=True)
        remaining = [probe for probe, _ in failures]
    for _, error in failures:
        print(error)
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("--base", default="https://raquezha.net")
    args = parser.parse_args()
    parts = urlsplit(args.base)
    if args.base != "https://raquezha.net" and not (
            parts.scheme == "http" and parts.hostname in {"127.0.0.1", "localhost"} and
            not parts.path and not parts.query and not parts.fragment and not parts.username):
        parser.error("Only the canonical production origin or a local HTTP fixture is allowed")
    try:
        with open(args.manifest) as stream:
            manifest = json.load(stream)
        return 0 if verify(args.base, manifest) else 1
    except (OSError, ValueError, TypeError, KeyError):
        print("Invalid release manifest; live verification failed closed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
