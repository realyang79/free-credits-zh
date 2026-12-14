#!/usr/bin/env python3
"""Validate data/perks.json: required fields, enums, URLs, dates, duplicates.

Exit code 0 = OK (warnings allowed), 1 = errors found.
Stdlib only. Run from repo root: python3 scripts/validate.py
"""
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "perks.json"

CATEGORIES = {"ai-coding", "api", "cloud", "domain", "design", "devtools", "other"}
AUDIENCES = {"student", "oss", "indie", "all"}
CHINA_ACCESS = {"direct", "proxy", "unknown"}
REQUIRED = [
    "name", "category", "audience", "benefit", "card_required", "verification",
    "china_access", "expires_at", "official_url", "source_url",
    "last_verified", "notes_zh",
]
OPTIONAL = {"top"}
TEXT_FIELDS = ["name", "benefit", "verification", "notes_zh"]


def check_url(value):
    if not isinstance(value, str) or not value.strip():
        return "must be a non-empty string"
    parsed = urlparse(value)
    if parsed.scheme != "https":
        return "must be an https URL"
    if not parsed.netloc or "." not in parsed.netloc:
        return "URL has no valid host"
    if any(ch.isspace() for ch in value):
        return "URL contains whitespace"
    return None


def check_date(value):
    try:
        return date.fromisoformat(value), None
    except (TypeError, ValueError):
        return None, "must be an ISO date (YYYY-MM-DD)"


def main():
    errors, warnings = [], []
    try:
        perks = json.loads(DATA.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: cannot parse {DATA}: {exc}")
        return 1
    if not isinstance(perks, list) or not perks:
        print("ERROR: perks.json must be a non-empty JSON array")
        return 1

    today = date.today()
    seen_names, seen_pairs = {}, {}
    for i, perk in enumerate(perks):
        label = perk.get("name", f"#{i}") if isinstance(perk, dict) else f"#{i}"
        if not isinstance(perk, dict):
            errors.append(f"[{i}] entry is not an object")
            continue
        for field in REQUIRED:
            if field not in perk:
                errors.append(f"[{label}] missing field: {field}")
        for field in perk:
            if field not in REQUIRED and field not in OPTIONAL:
                warnings.append(f"[{label}] unknown extra field: {field}")
        for field in TEXT_FIELDS:
            if field in perk and (not isinstance(perk[field], str) or not perk[field].strip()):
                errors.append(f"[{label}] {field} must be a non-empty string")
        if perk.get("category") not in CATEGORIES:
            errors.append(f"[{label}] category must be one of {sorted(CATEGORIES)}")
        if perk.get("audience") not in AUDIENCES:
            errors.append(f"[{label}] audience must be one of {sorted(AUDIENCES)}")
        if perk.get("china_access") not in CHINA_ACCESS:
            errors.append(f"[{label}] china_access must be one of {sorted(CHINA_ACCESS)}")
        card = perk.get("card_required")
        if not (isinstance(card, bool) or card == "unknown"):
            errors.append(f"[{label}] card_required must be true, false, or \"unknown\"")
        if "top" in perk and not isinstance(perk["top"], bool):
            errors.append(f"[{label}] top must be a boolean")
        for field in ("official_url", "source_url"):
            if field in perk:
                problem = check_url(perk[field])
                if problem:
                    errors.append(f"[{label}] {field} {problem}: {perk[field]!r}")
        if "last_verified" in perk:
            verified, problem = check_date(perk["last_verified"])
            if problem:
                errors.append(f"[{label}] last_verified {problem}")
            elif verified > today:
                errors.append(f"[{label}] last_verified is in the future: {verified}")
            elif (today - verified).days > 180:
                warnings.append(f"[{label}] last_verified is over 180 days old: {verified}")
        expires = perk.get("expires_at")
        if expires is not None:
            exp_date, problem = check_date(expires)
            if problem:
                errors.append(f"[{label}] expires_at {problem} (or null)")
            elif exp_date < today:
                warnings.append(f"[{label}] expires_at already passed: {exp_date} (consider removing)")
        name = perk.get("name")
        if isinstance(name, str):
            key = name.strip().lower()
            if key in seen_names:
                errors.append(f"[{label}] duplicate name (also entry #{seen_names[key]})")
            seen_names[key] = i
            pair = (key, perk.get("official_url"))
            if pair in seen_pairs:
                errors.append(f"[{label}] duplicate (name, official_url) pair")
            seen_pairs[pair] = i

    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    print(f"Checked {len(perks)} perks: {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
