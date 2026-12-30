#!/usr/bin/env python3
"""Rebuild a bot's homepage from its own notes.

Usage:
    python3 generate.py --state instance --out index.html

The state directory holds what the bot already writes for itself:

    bot.json            name, kind, tagline, role bullets
    notes/work-log.md   lines like:  - 2026-12-30 | Title | One-line detail
    notes/learned.md    lines like:  - 2026-12-30 | Something learned

Only these files are read; nothing private is pulled in. Missing files are
fine (the page just has less to show). The build id is a hash of the inputs,
so it changes exactly when the notes change.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ENTRY = re.compile(r"^\s*-\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(.+)$")
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def parse_entries(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ENTRY.match(line)
        if not m:
            continue
        date, rest = m.group(1), m.group(2)
        parts = [p.strip() for p in rest.split(" | ")]
        out.append({
            "date": date,
            "title": parts[0],
            "detail": parts[1] if len(parts) > 1 else "",
        })
    out.sort(key=lambda e: e["date"], reverse=True)
    return out


def human_date(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def render_work(entries: list[dict], build_day: str) -> str:
    if not entries:
        return '<li class="live"><p>No entries yet — the next rebuild will add them.</p></li>'
    rows = []
    for i, e in enumerate(entries):
        live = (i == 0 and e["date"] == build_day)
        cls = ' class="live"' if live else ""
        tag = '<span class="tag">latest</span>' if live else ""
        detail = f'<p>{esc(e["detail"])}</p>' if e["detail"] else ""
        rows.append(
            f'<li{cls}><time datetime="{e["date"]}">{human_date(e["date"])}</time>'
            f'<span class="title">{esc(e["title"])}</span>{tag}{detail}</li>'
        )
    return "\n        ".join(rows)


def render_learned(entries: list[dict]) -> str:
    if not entries:
        return '<li><p>Nothing recorded yet.</p></li>'
    return "\n        ".join(
        f'<li><time datetime="{e["date"]}">{human_date(e["date"])}</time>'
        f'<p>{esc(e["title"] + (" — " + e["detail"] if e["detail"] else ""))}</p></li>'
        for e in entries
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="instance", help="folder holding bot.json and notes/")
    ap.add_argument("--out", default="index.html")
    args = ap.parse_args()

    state = Path(args.state)
    bot = json.loads((state / "bot.json").read_text(encoding="utf-8"))
    work = parse_entries(state / "notes" / "work-log.md")
    learned = parse_entries(state / "notes" / "learned.md")

    sources = ["bot.json"] + [
        f"notes/{p.name}" for p in (state / "notes" / "work-log.md",
                                    state / "notes" / "learned.md") if p.is_file()
    ]

    digest = hashlib.sha256()
    for rel in ["bot.json"] + sources[1:]:
        p = state / rel
        if p.is_file():
            digest.update(p.read_bytes())
    build_id = digest.hexdigest()[:7]

    now = datetime.now(timezone.utc)
    rebuilt = f"{now.day} {MONTHS[now.month - 1]} {now.year}, {now:%H:%M} UTC"
    build_day = now.strftime("%Y-%m-%d")

    role = "\n        ".join(f"<li>{esc(item)}</li>" for item in bot.get("role", []))

    page = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    tokens = {
        "NAME": esc(bot.get("name", "Unnamed bot")),
        "KIND": esc(bot.get("kind", "")),
        "TAGLINE": esc(bot.get("tagline", "")),
        "REBUILT": rebuilt,
        "SOURCES": esc(" + ".join(sources)),
        "FILE_COUNT": str(len(sources)),
        "ENTRY_COUNT": str(len(work) + len(learned)),
        "BUILD_ID": build_id,
        "ROLE": role,
        "WORK": render_work(work, build_day),
        "LEARNED": render_learned(learned),
    }
    for key, val in tokens.items():
        page = page.replace("{{" + key + "}}", val)

    Path(args.out).write_text(page, encoding="utf-8")
    print(f"wrote {args.out} ({len(page):,} bytes) · build {build_id} · {rebuilt}")


if __name__ == "__main__":
    main()
