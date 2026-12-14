#!/usr/bin/env python3
"""Check that every official_url in data/perks.json is alive.

HEAD first, GET fallback (some sites reject HEAD). 403/429 usually means
bot protection rather than a dead link, so they are reported separately
as "blocked" and do not fail the run; 404/410/5xx/network errors fail.

Usage: python3 scripts/check_links.py [--timeout 10] [--workers 8]
Exit code 0 = no dead links, 1 = dead links found.
Stdlib only.
"""
import argparse
import json
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; free-credits-zh link checker; +https://github.com)"


def probe(url, timeout):
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, response.geturl()
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405, 501):
                continue  # retry with GET before judging
            return exc.code, url
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as exc:
            if method == "HEAD":
                continue
            return None, f"{type(exc).__name__}: {exc}"
    return None, "no response"


def classify(status):
    if status is not None and status < 400:
        return "ok"
    if status in (401, 403, 429):
        return "blocked"  # bot protection / auth wall, not proof of death
    return "dead"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    perks = json.loads((ROOT / "data" / "perks.json").read_text(encoding="utf-8"))
    urls = sorted({p["official_url"] for p in perks})
    names = {}
    for perk in perks:
        names.setdefault(perk["official_url"], []).append(perk["name"])

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(lambda u: (u, *probe(u, args.timeout)), urls))

    counts = {"ok": 0, "blocked": 0, "dead": 0}
    for url, status, detail in sorted(results, key=lambda r: (classify(r[1]), r[0])):
        verdict = classify(status)
        counts[verdict] += 1
        label = ", ".join(names[url])
        shown_status = status if status is not None else "ERR"
        extra = f" -> {detail}" if detail != url else ""
        print(f"[{verdict:7s}] {shown_status} {url} ({label}){extra}")

    print(
        f"\nChecked {len(urls)} unique official URLs: "
        f"{counts['ok']} ok, {counts['blocked']} blocked (bot protection), "
        f"{counts['dead']} dead."
    )
    return 1 if counts["dead"] else 0


if __name__ == "__main__":
    sys.exit(main())
