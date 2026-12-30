#!/usr/bin/env python3
"""Prune old GitHub Actions caches so the repository stays inside its quota.

The workflow keeps content-addressed caches only for the latest useful
state.  A cache family is identified from its key prefix, and the newest
entries in each family are retained.  The script uses only the standard
library and the Actions cache API through GITHUB_TOKEN.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"


def request(method: str, url: str, token: str, data: dict | None = None) -> dict:
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as response:
            payload = response.read()
        return json.loads(payload) if payload else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise RuntimeError(f"{method} {url} failed: {exc.code} {detail}") from exc


def list_caches(repo: str, token: str) -> list[dict]:
    rows: list[dict] = []
    page = 1
    while True:
        url = f"{API}/repos/{repo}/actions/caches?per_page=100&page={page}"
        data = request("GET", url, token)
        batch = data.get("actions_caches") or []
        rows.extend(batch)
        if len(batch) < 100:
            return rows
        page += 1


def family_and_keep(key: str) -> tuple[str, int]:
    if key.startswith("ccache-coverage-"):
        shard = key.rsplit("-", 1)[-1]
        return f"ccache-coverage-{shard}", 1
    if key.startswith("coverage-shard-"):
        parts = key.split("-", 3)
        shard = parts[2] if len(parts) > 2 else "unknown"
        return f"coverage-shard-{shard}", 1
    if key.startswith("analyzer-results-static-analysis-"):
        parts = key.split("-")
        scope = parts[4] if len(parts) > 4 else "unknown"
        shard = parts[5] if len(parts) > 5 and parts[5].isdigit() else "0"
        return f"analyzer-results-{scope}-{shard}", 2
    if key.startswith("results-static-analysis-"):
        return "legacy-results-static-analysis", 0
    for prefix in (
        "ccache-test-rocky-", "ccache-test-", "ccache-static-analysis-",
        "ccache-shared-audit-", "ccache-downstream-consumer-",
        "ccache-consumer-release-", "ccache-dbc-gate-", "ccache-sanitize-",
        "ccache-tsan-",
    ):
        if key.startswith(prefix):
            shard = key.rsplit("-", 1)[-1]
            if len(shard) == 1 and shard.isdigit():
                return f"{prefix}{shard}", 1
            return prefix.rstrip("-"), 2
    if key.startswith("dnf-rockylinux10-"):
        return "dnf-rockylinux10", 1
    if key.startswith("dnf-"):
        return key.rsplit("-", 1)[0], 1
    for prefix in ("tsan-scratch-gcc-", "tsan-scratch-test-rocky-",
                   "tsan-scratch-sanitize-"):
        if key.startswith(prefix):
            return prefix.rstrip("-"), 1
    if key.startswith("tsan-scratch-"):
        return key.rsplit("-", 1)[0], 1
    if key.startswith("apt-"):
        return key.rsplit("-", 1)[0], 1
    if key.startswith("setup-uv-"):
        return "setup-uv", 2
    for prefix in ("test-result-", "sanitize-result-", "tsan-result-",
                   "test-rocky-result-"):
        if key.startswith(prefix):
            rest = key[len(prefix):]
            head = rest.split("-", 1)[0]
            if head.isdigit():
                return f"{prefix}{head}", 1
            return prefix.rstrip("-"), 2
    return key, 1


def prune(repo: str, token: str, dry_run: bool) -> int:
    caches = list_caches(repo, token)
    families: dict[str, list[dict]] = {}
    for cache in caches:
        family, _keep = family_and_keep(str(cache.get("key", "")))
        families.setdefault(family, []).append(cache)
    removed = 0
    freed = 0
    for family, items in sorted(families.items()):
        _family, keep = family_and_keep(str(items[0].get("key", "")))
        items.sort(key=lambda item: (str(item.get("created_at", "")),
                                     int(item.get("id", 0))), reverse=True)
        for item in items[keep:]:
            size = int(item.get("size_in_bytes", 0))
            print(f"delete {family}: {item.get('id')} {item.get('key')} ({size} bytes)")
            if not dry_run:
                request("DELETE", f"{API}/repos/{repo}/actions/caches/{item['id']}", token)
            removed += 1
            freed += size
    print(f"pruned {removed} caches, {freed} bytes; kept {len(caches) - removed} of {len(caches)}")
    return removed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    args = parser.parse_args(argv)
    if not args.repo or not args.token:
        sys.stderr.write("prune_caches.py: GITHUB_REPOSITORY and GITHUB_TOKEN are required\n")
        return 2
    try:
        prune(args.repo, args.token, args.dry_run)
    except RuntimeError as exc:
        sys.stderr.write(f"prune_caches.py: {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
