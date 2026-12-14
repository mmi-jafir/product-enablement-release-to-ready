#!/usr/bin/env python3
"""
Quality gate for release items (Quillmont Product Enablement).

WHAT IT DOES
    Checks every release item against the Release Information Standard and
    writes results/quality_gate_report.md.

HOW TO RUN
    python 01_release_standard/quality_gate.py                    all releases
    python 01_release_standard/quality_gate.py --release 2026.19  one release on screen
    (Python 3.8 or newer. No packages to install: standard library only.)
    The report file always covers all releases.

THE RHYTHM
    A change is built in sprint N and goes live on the Monday after sprint N+1.
    Lead time = working days (Monday to Friday, no holidays) from the day the
    information was received to go-live. It is decided FOR EACH ITEM:
        10 or more  -> Standard track  (all nine fields)
        under 10    -> Fast track      (minimum fields now; "How to enable" and
                                         "Knowledge base impact" within 5
                                         working days after go-live)

THE FIVE CHECKS (see release_information_standard.md)
    1. Required fields are present.
    2. "Breaking change" says yes or no.
    3. If breaking: "Action required" is filled in.
    4. "What changes" has at least 60 characters.
    5. No ticket numbers and no internal terms in the title or description.

PRIORITY LABELS
    Before go-live  every open point the standard needs before go-live.
                    Items that are breaking, or where nobody said whether
                    they are breaking, are listed first.
    Can wait        fast-track fields that are due after go-live.

NOTE ON WORDING
    Open points are things "to complete together with Development".
    The gate never blames people.
"""

import argparse
import csv
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

# ----------------------------------------------------------------------------
# Settings: all rules in one place
# ----------------------------------------------------------------------------
FAST_TRACK_THRESHOLD = 10      # working days; below this an item is "fast track"
FOLLOW_UP_DAYS = 5             # fast track: working days after go-live for the rest
MIN_WHAT_CHANGES_CHARS = 60    # writing rule 3

MINIMUM_FIELDS = [             # needed before go-live on both tracks
    ("title", "Title"),
    ("module", "Module"),
    ("type", "Type"),
    ("what_changes", "What changes"),
    ("who_is_affected", "Who is affected"),
    ("breaking_change", "Breaking change (yes or no)"),
]
LATER_FIELDS = [               # may follow after go-live on the fast track
    ("how_to_enable", "How to enable"),
    ("kb_impact", "Knowledge base impact"),
]

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GLOSSARY = ROOT / "02_knowledge_base" / "glossary.md"
REPORT = Path(__file__).resolve().parent / "results" / "quality_gate_report.md"

TICKET_PATTERN = re.compile(r"\b[A-Z]{2,}-\d+\b")                 # e.g. FIN-482


def glossary_words(heading: str) -> list:
    """
    Read the words in the first column of one table in glossary.md.
    The glossary is the single source of truth: change it there, and the
    checks change too.
    """
    text = GLOSSARY.read_text(encoding="utf-8")
    section = text.split(f"## {heading}", 1)[1].split("\n## ", 1)[0]
    words = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] not in ("Avoid", "") and not set(cells[0]) <= set("-: "):
            words += [w.strip() for w in cells[0].split(",") if w.strip()]
    return words


def word_pattern(words: list):
    """A pattern that finds any of the words as whole words (so "calculated" is NOT "calc")."""
    return re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", re.IGNORECASE)


INTERNAL_TERMS = word_pattern(glossary_words("Words to use instead"))


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def working_days_between(start: date, end: date) -> int:
    """Count Monday-Friday days after `start` up to and including `end`."""
    days, current = 0, start
    while current < end:
        current += timedelta(days=1)
        if current.weekday() < 5:
            days += 1
    return days


def add_working_days(start: date, n: int) -> date:
    """The date n working days after `start`."""
    current = start
    while n > 0:
        current += timedelta(days=1)
        if current.weekday() < 5:
            n -= 1
    return current


def read_csv(path: Path):
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def check_item(item: dict, track: str):
    """
    Returns (open_points, later_points). Each point is (category, text).
      open_points  = needed before go-live (they decide if the item is ready)
      later_points = fast-track fields that are due after go-live
    """
    open_points, later_points = [], []

    # Checks 1 and 2: required fields; an empty breaking flag is reported once.
    for key, label in MINIMUM_FIELDS:
        if not item[key]:
            open_points.append((label, f"{label}: to complete"))
    breaking = item["breaking_change"].lower()
    if breaking and breaking not in ("yes", "no"):
        open_points.append(("Breaking change (yes or no)", "Breaking change: write yes or no"))

    # Check 3: a breaking change needs an action.
    if breaking == "yes" and not item["action_required"]:
        open_points.append(("Action required (breaking change)",
                            "Action required: who must do what, and by when"))

    # Check 1, second half: on the fast track these may follow after go-live.
    for key, label in LATER_FIELDS:
        if not item[key]:
            point = (label, f"{label}: to complete")
            (later_points if track == "Fast track" else open_points).append(point)

    # Check 4: length of "what changes".
    what = item["what_changes"]
    if what and len(what) < MIN_WHAT_CHANGES_CHARS:
        open_points.append(("What changes too short",
                            f"What changes: {len(what)} characters, at least {MIN_WHAT_CHANGES_CHARS} needed"))

    # Check 5: client language in title and description.
    text = f"{item['title']} {item['what_changes']}"
    for match in sorted(set(TICKET_PATTERN.findall(text))):
        open_points.append(("Ticket number in text",
                            f"Ticket number '{match}': describe the change in client language"))
    for match in sorted({m.lower() for m in INTERNAL_TERMS.findall(text)}):
        open_points.append(("Internal term in text",
                            f"Internal term '{match}': use client language"))

    return open_points, later_points


def risk_order(item: dict) -> int:
    """0 = breaking, 1 = breaking not stated, 2 = not breaking (for sorting)."""
    flag = item["breaking_change"].lower()
    return 0 if flag == "yes" else 1 if not flag else 2


def evaluate():
    """Check every item. Returns releases and a list of result dicts, one per item."""
    releases = read_csv(DATA / "releases.csv")
    items = read_csv(DATA / "release_items.csv")
    go_live = {r["release"]: date.fromisoformat(r["go_live"]) for r in releases}

    results = []
    for item in items:
        gl = go_live[item["release"]]
        received = date.fromisoformat(item["information_received_on"])
        lead = working_days_between(received, gl)
        track = "Fast track" if lead < FAST_TRACK_THRESHOLD else "Standard"
        open_now, later = check_item(item, track)
        open_full, _ = check_item(item, "Standard")
        results.append({
            "item": item, "lead": lead, "track": track, "go_live": gl,
            "open": open_now, "later": later,
            "ready": not open_now, "ready_full": not open_full,
            "due_after": add_working_days(gl, FOLLOW_UP_DAYS) if later else None,
        })
    return releases, results


# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
def build_report(releases, results) -> str:
    by_rel = {r["release"]: [x for x in results if x["item"]["release"] == r["release"]] for r in releases}

    # Summary per release
    summary, chart_labels, chart_values = [], [], []
    for r in releases:
        res = by_rel[r["release"]]
        n = len(res)
        ready = sum(x["ready"] for x in res)
        full = sum(x["ready_full"] for x in res)
        fast = sum(x["track"] == "Fast track" for x in res)
        arrival = "all on time" if fast == 0 else f"{fast} at short notice (fast track)"
        ready_text = f"**{ready} of {n}**" + (" (minimum)" if fast else "")
        summary.append(f"| {r['release']} | {r['go_live']} | {r['standard_in_use']} | {arrival} "
                       f"| {ready_text} | {full} of {n} |")
        chart_labels.append(f'"{r["release"]}"')
        chart_values.append(str(ready))

    # Phases (the before-and-after story)
    def phase(rels):
        res = [x for rel in rels for x in by_rel[rel]]
        return sum(x["ready"] for x in res), len(res)
    no_tpl = [r["release"] for r in releases if r["standard_in_use"] == "no"]
    tpl_on_time = [r["release"] for r in releases if r["standard_in_use"] == "yes"
                   and all(x["track"] == "Standard" for x in by_rel[r["release"]])]
    tpl_fast = [r["release"] for r in releases if r["standard_in_use"] == "yes"
                and any(x["track"] == "Fast track" for x in by_rel[r["release"]])]
    phases = []
    for name, rels in [("Before the template (free formats)", no_tpl),
                       ("Template in use, items on time", tpl_on_time),
                       ("Template in use, items at short notice (fast track)", tpl_fast)]:
        if rels:
            ok, n = phase(rels)
            phases.append(f"| {name} | {rels[0]}" + (f" to {rels[-1]}" if len(rels) > 1 else "")
                          + f" | **{ok} of {n}** ({round(100 * ok / n)}%) |")

    # Arrival timeline
    timeline = [f"| {x['item']['release']} | {x['item']['item_id']} | {x['item']['sprint']} "
                f"| {x['item']['information_received_on']} | {x['lead']} | {x['track']} |"
                for x in results]

    # Most common open points (count each type once per item)
    counts = Counter()
    for x in results:
        for cat in {c for c, _ in x["open"]}:
            counts[cat] += 1
    # Sort by count, then by name, so the report is the same on every run
    common = [f"| {cat} | {n} |" for cat, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]

    # Priority list: before go-live (riskiest first), then can wait
    before = sorted([x for x in results if x["open"]],
                    key=lambda x: (risk_order(x["item"]), x["item"]["item_id"]))
    before_lines = []
    for x in before:
        it = x["item"]
        risk = {0: "breaking change", 1: "breaking not stated", 2: "not breaking"}[risk_order(it)]
        before_lines.append(f"| {it['item_id']} | {it['title']} | {risk} | {len(x['open'])} |")
    later_lines = [f"| {x['item']['item_id']} | {x['item']['title']} | "
                   f"{', '.join(c for c, _ in x['later'])} | {x['due_after']} |"
                   for x in results if x["later"]]

    # Details per release
    details = []
    for r in releases:
        lines = [f"### Release {r['release']} · go-live {r['go_live']}\n"]
        for x in by_rel[r["release"]]:
            it = x["item"]
            if x["ready"] and x["later"]:
                status = "ready (minimum), rest due after go-live"
            else:
                status = "ready" if x["ready"] else "open points"
            lines.append(f"**{it['item_id']}** {it['title']}  \n"
                         f"*{it['module']}, {it['type']}, {x['track'].lower()}* · status: **{status}**")
            for _c, text in x["open"]:
                lines.append(f"- Before go-live, to complete together with Development: {text}")
            for _c, text in x["later"]:
                lines.append(f"- Can wait, due by {x['due_after']}: {text}")
            lines.append("")
        details.append("\n".join(lines))

    nl = "\n"
    return f"""# Quality gate report

*Generated by `quality_gate.py` from the files in `data/`. Every number is computed by code. Quillmont is a fictional company and the data is synthetic, with designed patterns.*

**Rhythm:** a release every two weeks. A change is built in one sprint and goes live on the Monday after the next sprint. The track (standard or fast track) is decided for each item from its lead time.

## Results by phase

| Phase | Releases | Items ready |
|---|---|---|
{nl.join(phases)}

**How to read this:** the template made the information consistent. When changes came at short notice, the fast track still gave client-facing teams the essential information before go-live.

## Results per release

| Release | Go-live | Template in use | Arrival | Items ready (rules of its track) | Items ready (full standard) |
|---|---|---|---|---|---|
{nl.join(summary)}

```mermaid
xychart-beta
    title "Items ready per release (of 3)"
    x-axis [{", ".join(chart_labels)}]
    y-axis "Items ready" 0 --> 3
    bar [{", ".join(chart_values)}]
```

## Priority list

**Before go-live** (riskiest first: breaking changes, then items where nobody stated whether they are breaking)

| Item | Title | Risk | Open points |
|---|---|---|---:|
{nl.join(before_lines) if before_lines else "| – | none | – | – |"}

**Can wait** (fast track: due within {FOLLOW_UP_DAYS} working days after go-live)

| Item | Title | Still to state | Due by |
|---|---|---|---|
{nl.join(later_lines) if later_lines else "| – | none | – | – |"}

## Most common open points

Input for the monthly template review with Development. Each item is counted once per type of open point.

| Open point | Number of items |
|---|---:|
{nl.join(common)}

## When the information arrived

| Release | Item | Built in sprint | Received on | Working days to go-live | Track |
|---|---|---|---|---:|---|
{nl.join(timeline)}

## Open points per item

{nl.join(details)}"""


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Check release items against the standard.")
    parser.add_argument("--release", help="show only this release on screen, e.g. 2026.19")
    args = parser.parse_args()

    releases, results = evaluate()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(build_report(releases, results), encoding="utf-8")

    shown = [x for x in results if not args.release or x["item"]["release"] == args.release]
    if args.release and not shown:
        print(f"No items found for release {args.release}.")
        return
    print(f"Quality gate finished. Full report: {REPORT.relative_to(ROOT)}\n")
    for x in shown:
        it = x["item"]
        status = "ready" if x["ready"] else f"{len(x['open'])} open point(s) before go-live"
        extra = f"; can wait until {x['due_after']}: {', '.join(c for c, _ in x['later'])}" if x["later"] else ""
        print(f"{it['release']}  {it['item_id']:6} {x['track']:<10} {status}{extra}")


if __name__ == "__main__":
    main()
