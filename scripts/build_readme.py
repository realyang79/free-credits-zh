#!/usr/bin/env python3
"""Generate README tables and embed perk data into docs/index.html.

Reads data/perks.json (single source of truth) and rewrites the marked
sections in README.md / README.en.md / docs/index.html:

  <!-- PERKS:TOP:START --> ... <!-- PERKS:TOP:END -->
  <!-- PERKS:ALL:START --> ... <!-- PERKS:ALL:END -->
  /* PERKS_DATA:START */ ... /* PERKS_DATA:END */   (docs/index.html)

The static site embeds a generated copy of the data so it works when
GitHub Pages serves only the /docs folder (../data would be unreachable).
Stdlib only. Run from repo root: python3 scripts/build_readme.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CATEGORY_ZH = {
    "ai-coding": "AI 编程", "api": "API", "cloud": "云服务", "domain": "域名",
    "design": "设计", "devtools": "开发工具", "other": "其他",
}
AUDIENCE_ZH = {"student": "学生", "oss": "开源维护者", "indie": "独立开发者", "all": "所有人"}
CHINA_ZH = {"direct": "国内直连", "proxy": "需代理", "unknown": "未知（未实测）"}
CARD_ZH = {True: "需绑卡", False: "免绑卡", "unknown": "未知"}


def esc(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def row_zh(p):
    expires = p["expires_at"] or "—"
    return (
        f"| [{esc(p['name'])}]({p['official_url']}) | {CATEGORY_ZH[p['category']]} "
        f"| {AUDIENCE_ZH[p['audience']]} | {esc(p['benefit'])} "
        f"| {CARD_ZH[p['card_required']]} | {esc(p['verification'])} "
        f"| {CHINA_ZH[p['china_access']]} | {expires} | {p['last_verified']} |"
    )


def table_zh(perks):
    lines = [
        "| 名称 | 分类 | 对象 | 免费额度 | 绑卡 | 验证方式 | 国内访问 | 截止 | 核实日期 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    lines += [row_zh(p) for p in perks]
    return "\n".join(lines)


def row_en(p):
    expires = p["expires_at"] or "—"
    card = {True: "card required", False: "no card", "unknown": "unknown"}[p["card_required"]]
    return (
        f"| [{esc(p['name'])}]({p['official_url']}) | {p['category']} | {p['audience']} "
        f"| {card} | {expires} | {p['last_verified']} |"
    )


def table_en(perks):
    lines = [
        "| Name | Category | Audience | Card | Expires | Last verified |",
        "|---|---|---|---|---|---|",
    ]
    lines += [row_en(p) for p in perks]
    return "\n".join(lines)


def stats_zh(perks):
    cats = Counter(p["category"] for p in perks)
    auds = Counter(p["audience"] for p in perks)
    cat_text = "、".join(f"{CATEGORY_ZH[k]} {v}" for k, v in sorted(cats.items()))
    aud_text = "、".join(f"{AUDIENCE_ZH[k]} {v}" for k, v in sorted(auds.items()))
    return f"共 **{len(perks)}** 条（分类：{cat_text}；对象：{aud_text}）。"


def replace_section(text, marker, content, path):
    pattern = re.compile(
        re.escape(f"<!-- {marker}:START -->") + r".*?" + re.escape(f"<!-- {marker}:END -->"),
        re.DOTALL,
    )
    if not pattern.search(text):
        raise SystemExit(f"ERROR: marker {marker} not found in {path}")
    return pattern.sub(f"<!-- {marker}:START -->\n{content}\n<!-- {marker}:END -->", text, count=1)


def main():
    perks = json.loads((ROOT / "data" / "perks.json").read_text(encoding="utf-8"))
    top = [p for p in perks if p.get("top")]

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = replace_section(text, "PERKS:STATS", stats_zh(perks), readme)
    text = replace_section(text, "PERKS:TOP", table_zh(top), readme)
    text = replace_section(text, "PERKS:ALL", table_zh(perks), readme)
    readme.write_text(text, encoding="utf-8")

    readme_en = ROOT / "README.en.md"
    text = readme_en.read_text(encoding="utf-8")
    text = replace_section(text, "PERKS:TOP", table_en(top), readme_en)
    text = replace_section(text, "PERKS:ALL", table_en(perks), readme_en)
    readme_en.write_text(text, encoding="utf-8")

    index = ROOT / "docs" / "index.html"
    text = index.read_text(encoding="utf-8")
    embedded = json.dumps(perks, ensure_ascii=False, separators=(",", ":"))
    pattern = re.compile(r"/\* PERKS_DATA:START \*/.*?/\* PERKS_DATA:END \*/", re.DOTALL)
    if not pattern.search(text):
        raise SystemExit(f"ERROR: PERKS_DATA marker not found in {index}")
    text = pattern.sub(f"/* PERKS_DATA:START */{embedded}/* PERKS_DATA:END */", text, count=1)
    index.write_text(text, encoding="utf-8")

    print(f"Built README.md, README.en.md, docs/index.html from {len(perks)} perks ({len(top)} top picks).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
