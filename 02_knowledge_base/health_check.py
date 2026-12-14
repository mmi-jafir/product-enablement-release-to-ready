#!/usr/bin/env python3
"""
Knowledge base health check (Quillmont Product Enablement).

WHAT IT DOES
    Compares the 12 knowledge base articles in kb/ with the release items in
    data/ and writes results/knowledge_health_report.md: what is out of date,
    what is missing, and what to do first.

HOW TO RUN
    python 02_knowledge_base/health_check.py                     as of 2026-09-14
    python 02_knowledge_base/health_check.py --as-of 2026-08-31  any other date
    (Standard library only. It reuses the rules of ../01_release_standard/quality_gate.py.)

THE FOUR CHECKS
    1. Not updated for a release: a release item names an article, but the
       article's covers_version is older than that item's release.
    2. Missing article: a release item says "new", but no article lists it in
       related_items.
    3. Review overdue: last_reviewed + review_every_months is before the date.
    4. No owner.

TWO DATES PER ARTICLE
    covers_version  the last release whose changes are included in the article
    last_reviewed   the last FULL check of the whole article; updating one
                    paragraph for a release does not count as a full review

PRIORITY LABELS (same idea as the quality gate)
    Do first        the task concerns a breaking change or a change clients will
                    notice (Sales is affected). Client deadlines come first.
    Can wait        overdue reviews, missing owners, fast-track details that are
                    due after go-live, and changes whose impact is still unclear.
"""

import argparse
import re
import sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "01_release_standard"))
from quality_gate import evaluate, read_csv, DATA   # noqa: E402  (reuse one set of rules)

KB_DIR = HERE / "kb"
REPORT = HERE / "results" / "knowledge_health_report.md"
DEFAULT_AS_OF = "2026-09-14"   # go-live of release 2026.19


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def read_article(path: Path) -> dict:
    """Read the front matter (the lines between the two '---')."""
    text = path.read_text(encoding="utf-8")
    block = text.split("---")[1]
    meta = {}
    for line in block.strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    meta["related_items"] = [x.strip() for x in meta.get("related_items", "").split(",") if x.strip()]
    meta["review_every_months"] = int(meta["review_every_months"])
    return meta


def add_months(d: date, months: int) -> date:
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    for day in (d.day, 30, 29, 28):           # handle short months
        try:
            return date(year, month, day)
        except ValueError:
            continue


def client_deadline(item: dict):
    """The first date written in 'action required', e.g. '30 September 2026'."""
    m = re.search(r"\b(\d{1,2} [A-Z][a-z]+ \d{4})\b", item["action_required"])
    return datetime.strptime(m.group(1), "%d %B %Y").date() if m else None


def is_client_visible(item: dict) -> bool:
    return "sales" in item["who_is_affected"].lower()


# ----------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------
def run_checks(as_of: date):
    releases, results = evaluate()
    order = {r["release"]: i for i, r in enumerate(releases)}           # release order
    go_live = {r["release"]: date.fromisoformat(r["go_live"]) for r in releases}
    live = [r["release"] for r in releases if go_live[r["release"]] <= as_of]
    articles = {a["id"]: a for a in (read_article(p) for p in sorted(KB_DIR.glob("KB-*.md")))}
    released = [x for x in results if x["item"]["release"] in live]    # only what is live

    tasks = []   # each task: dict(article, item, check, detail, priority, deadline, sort)
    deadlines = []   # client deadlines still ahead, for the monthly briefs

    for x in released:
        it = x["item"]
        kb = it["kb_impact"]
        urgent = it["breaking_change"].lower() == "yes" or is_client_visible(it)
        deadline = client_deadline(it)
        if deadline and deadline >= as_of:
            deadlines.append(dict(date=deadline, item=it, kb=kb))

        # Check 1: not updated for a release
        if kb.startswith("KB-") and kb in articles:
            art = articles[kb]
            if order[art["covers_version"]] < order[it["release"]]:
                behind = len([r for r in live if order[r] >= order[it["release"]]])
                days = (as_of - go_live[it["release"]]).days
                tasks.append(dict(
                    article=kb, item=it["item_id"], check="Not updated for a release",
                    detail=f"{it['title']} ({it['release']}) is not in the article yet. "
                           f"Out of date for {behind} release(s), {days} days.",
                    priority="Do first" if urgent else "Can wait", deadline=deadline))

        # Check 2: missing article
        if kb.lower() == "new" and not any(it["item_id"] in a["related_items"] for a in articles.values()):
            tasks.append(dict(
                article="(missing)", item=it["item_id"], check="Missing article",
                detail=f"{it['title']} ({it['release']}) needs a new article; none exists.",
                priority="Do first" if urgent else "Can wait", deadline=deadline))

        # Knowledge base impact not stated yet
        if not kb:
            if x["track"] == "Fast track":
                detail = f"Knowledge base impact still to state (fast track, due by {x['due_after']})."
            else:
                detail = "Knowledge base impact not stated; to clarify together with Development."
            tasks.append(dict(article="(to state)", item=it["item_id"], check="Impact not stated",
                              detail=f"{it['title']}: {detail}", priority="Can wait", deadline=None))

    for a in articles.values():
        # Check 3: review overdue
        due = add_months(date.fromisoformat(a["last_reviewed"]), a["review_every_months"])
        if due < as_of:
            tasks.append(dict(article=a["id"], item="", check="Review overdue",
                              detail=f"Full review was due on {due} ({(as_of - due).days} days ago).",
                              priority="Can wait", deadline=None))
        # Check 4: no owner
        if not a["owner"]:
            tasks.append(dict(article=a["id"], item="", check="No owner",
                              detail="Nobody is responsible for keeping this article current.",
                              priority="Can wait", deadline=None))

    return articles, tasks, live, sorted(deadlines, key=lambda d: d["date"])


# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
def build_report(articles, tasks, live, deadlines, as_of: date) -> str:
    nl = "\n"
    with_tasks = {t["article"] for t in tasks if t["article"].startswith("KB-")}
    healthy = len(articles) - len(with_tasks)
    missing = sum(t["check"] == "Missing article" for t in tasks)

    def sort_key(t):
        return (t["deadline"] or date.max, t["article"], t["item"])
    before = sorted([t for t in tasks if t["priority"] == "Do first"], key=sort_key)
    later = sorted([t for t in tasks if t["priority"] == "Can wait"], key=lambda t: (t["check"], t["article"], t["item"]))

    def row(t):
        dl = f"{t['deadline']} ({(t['deadline'] - as_of).days} days)" if t["deadline"] else "–"
        return f"| {t['article']} | {t['item'] or '–'} | {t['check']} | {t['detail']} | {dl} |"

    # Next sprint label from the sprint calendar
    sprints = read_csv(DATA / "sprints.csv")
    nxt = [s for s in sprints if date.fromisoformat(s["start"]) >= as_of]
    next_sprint = nxt[0]["sprint"] if nxt else f"S{int(sprints[-1]['sprint'][1:]) + 1:02d}"

    overview = []
    for a in articles.values():
        due = add_months(date.fromisoformat(a["last_reviewed"]), a["review_every_months"])
        n = sum(t["article"] == a["id"] for t in tasks)
        status = "healthy" if n == 0 else f"{n} task(s)"
        overview.append(f"| {a['id']} | {a['title']} | {a['owner'] or '**none**'} | {a['covers_version']} "
                        f"| {a['last_reviewed']} | {due} | {status} |")

    stale = {t["article"] for t in tasks if t["check"] == "Not updated for a release"}
    dl_rows = [f"| {d['date']} ({(d['date'] - as_of).days} days) | {d['item']['item_id']} {d['item']['title']} "
               f"| {d['item']['action_required']} | "
               f"{d['kb'] + (' (not updated yet)' if d['kb'] in stale else '') if d['kb'] else '–'} |"
               for d in deadlines]

    todo = [f"{i}. **{t['priority']}** · {t['article']}{' / ' + t['item'] if t['item'] else ''}: {t['check'].lower()}"
            for i, t in enumerate(before + later, 1)]

    return f"""# Knowledge base health report

*Generated by `health_check.py` as of **{as_of}**. Releases live by then: {live[0]} to {live[-1]}. Every number is computed by code. Quillmont is a fictional company and the data is synthetic, with designed patterns.*

## Summary

**{healthy} of {len(articles)} articles are healthy.** {len(with_tasks)} articles need work, {missing} article is missing, {len(before)} tasks come first and {len(later)} can wait.

## Do first

Breaking changes and changes clients will notice. Earliest client deadline first.

| Article | Item | Check | What to do | Client deadline |
|---|---|---|---|---|
{nl.join(row(t) for t in before) if before else "| – | – | – | none | – |"}

## Can wait

| Article | Item | Check | What to do | Client deadline |
|---|---|---|---|---|
{nl.join(row(t) for t in later) if later else "| – | – | – | none | – |"}

## Upcoming client deadlines

Actions clients or Delivery must take, from releases already live. Used in the monthly briefs.

| Deadline | Change | Action required | Help article |
|---|---|---|---|
{nl.join(dl_rows) if dl_rows else "| – | none | – | – |"}

## Task list for Product Enablement, sprint {next_sprint}

{nl.join(todo)}

## All articles

`covers_version` = the last release whose changes are in the article. `last_reviewed` = the last full check of the whole article.

| Article | Title | Owner | Covers version | Last reviewed | Next full review | Status |
|---|---|---|---|---|---|---|
{nl.join(overview)}
"""


def main():
    parser = argparse.ArgumentParser(description="Check the knowledge base against the releases.")
    parser.add_argument("--as-of", default=DEFAULT_AS_OF, help="date to check, YYYY-MM-DD")
    args = parser.parse_args()
    as_of = date.fromisoformat(args.as_of)

    articles, tasks, live, deadlines = run_checks(as_of)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(build_report(articles, tasks, live, deadlines, as_of), encoding="utf-8")

    healthy = len(articles) - len({t["article"] for t in tasks if t["article"].startswith("KB-")})
    print(f"Health check as of {as_of}: {healthy} of {len(articles)} articles healthy. "
          f"Report: {REPORT.relative_to(ROOT)}")
    for t in sorted(tasks, key=lambda t: (t["priority"] != "Do first", t["article"])):
        print(f"  {t['priority']:<9} {t['article']:<10} {t['item'] or '':<6} {t['check']}")


if __name__ == "__main__":
    main()
