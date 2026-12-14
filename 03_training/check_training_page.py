#!/usr/bin/env python3
"""
Check the training page against the data (Quillmont Product Enablement).

WHAT IT DOES
    Reads the content inside training_environment.html and checks that it
    matches the release data, the knowledge base and the glossary, so a wrong
    date or an invented item cannot slip onto the page.

HOW TO RUN
    python 03_training/check_training_page.py
    (Standard library only.)

THE CHECKS
    1. Each quiz question has 4 options and exactly one correct answer;
       5 quiz questions and 3 practice questions per role.
    2. Every item number (R18-1) and help article (KB-05) exists.
    3. Every date matches a date in the data (go-lives, deadlines, follow-ups).
    4. No internal or blame words (glossary). No promise words in anything a
       person is meant to say. Wrong quiz answers, explanations and the bad
       sentence of a "what NOT to say" question may contain them on purpose.
    5. The glossary tab has exactly the terms of glossary.md.
    6. Every help article the knowledge base health check marks "not updated"
       is described as "being updated" in what people learn or say.
"""

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "02_knowledge_base" / "release_digest"))
sys.path.insert(0, str(ROOT / "02_knowledge_base"))
import draft_release_digest as digest          # noqa: E402  (same word lists and date rules)
from health_check import run_checks            # noqa: E402
from quality_gate import read_csv             # noqa: E402

PAGE = HERE / "training_environment.html"
MONTHS = digest.MONTHS


def load_content() -> dict:
    html = PAGE.read_text(encoding="utf-8")
    block = html.split('id="training-content">', 1)[1].split("</script>", 1)[0]
    return json.loads(block.replace("<\\/", "</"))


def all_texts(c: dict, said_only=False):
    """Every text on the page. said_only = only what a person is meant to say or learn."""
    out = []
    for l in c["lessons"]:
        out += [l["title"], l["flag"], l["what"], l["why"], l["delivery"], l["sales"]]
    for role in ("delivery", "sales"):
        for q in c["quiz"][role]:
            right, others = q["options"][q["correct"]], [o for i, o in enumerate(q["options"]) if i != q["correct"]]
            if not said_only:
                out += [q["q"], q["explain"], right] + others
            elif q.get("not_say"):
                out += others          # "what NOT to say": the correct answer is the bad sentence
            else:
                out += [right]         # explanations may discuss promises; they teach, they are not said
        for p in c["practice"][role]:
            out += [p["q"], p["a"]]
    return out


def main():
    c = load_content()
    problems = []

    # 1. Structure
    for role in ("delivery", "sales"):
        if len(c["quiz"][role]) != 5: problems.append(f"{role}: {len(c['quiz'][role])} quiz questions, 5 expected")
        if len(c["practice"][role]) != 3: problems.append(f"{role}: {len(c['practice'][role])} practice questions, 3 expected")
        for i, q in enumerate(c["quiz"][role], 1):
            if len(q["options"]) != 4 or not 0 <= q["correct"] < 4:
                problems.append(f"{role} quiz {i}: needs 4 options and one correct answer")
            if len(set(q["options"])) != 4:
                problems.append(f"{role} quiz {i}: two options are the same")

    text = "\n".join(all_texts(c))
    # 2. Item numbers and help articles exist
    items = {r["item_id"] for r in read_csv(digest.ROOT / "data" / "release_items.csv")}
    articles = {p.stem for p in (ROOT / "02_knowledge_base" / "kb").glob("KB-*.md")}
    for i in sorted(set(re.findall(r"\bR\d+-\d+\b", text)) - items): problems.append(f"unknown item {i}")
    for k in sorted(set(re.findall(r"\bKB-\d{2}\b", text)) - articles): problems.append(f"unknown article {k}")

    # 3. Dates
    allowed = set()
    releases = [r["release"] for r in read_csv(digest.ROOT / "data" / "releases.csv")]
    for r in releases:
        allowed |= digest.collect(r)["allowed_dates"]
    for d, m, y in re.findall(rf"\b(\d{{1,2}}) ({MONTHS})(?: (\d{{4}}))?\b", text):
        when = datetime.strptime(f"{d} {m} {y or 2026}", "%d %B %Y").date()
        if when not in allowed: problems.append(f"date not in the data: {d} {m} {y}".strip())

    # 4. Words
    for w in sorted({m.lower() for m in digest.INTERNAL.findall(text)}): problems.append(f"internal word: {w}")
    for w in sorted({m.lower() for m in digest.BLAME.findall(text)}): problems.append(f"blame word: {w}")
    said = "\n".join(all_texts(c, said_only=True))
    for w in sorted({m.lower() for m in digest.PROMISES.findall(said)}): problems.append(f"promise word: {w}")

    # 5. Glossary tab = glossary.md
    g = (ROOT / "02_knowledge_base" / "glossary.md").read_text(encoding="utf-8")
    g = g.split("## Product and process terms", 1)[1].split("\n## ", 1)[0]
    md_terms = []
    for line in g.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 3 and cells[0] != "Term" and not set(cells[0]) <= set("-: "):
            md_terms.append(tuple(cells))
    page_terms = [(t["term"], t["meaning"], t["german"]) for t in c["glossary"]]
    if md_terms != page_terms: problems.append("glossary tab differs from glossary.md")

    # 6. Outdated help articles are described as being updated (in what people learn or say)
    _, tasks, _, _ = run_checks(date(2026, 9, 14))
    stale = {t["article"] for t in tasks if t["check"] == "Not updated for a release"}
    learned = [l[f] for l in c["lessons"] for f in ("delivery", "sales", "what", "why")]
    learned += [p["a"] for r in ("delivery", "sales") for p in c["practice"][r]]
    learned += [q["options"][q["correct"]] + " " + q["explain"] for r in ("delivery", "sales") for q in c["quiz"][r]]
    for t in learned:
        for k in stale:
            if k in t and "being updated" not in t and "not yet updated" not in t:
                problems.append(f"{k} named without saying it is being updated: {t[:60]}")

    n = len(c["quiz"]["delivery"]) + len(c["quiz"]["sales"])
    print(f"Training page: {len(c['lessons'])} lessons, {n} quiz questions, "
          f"{len(c['practice']['delivery']) + len(c['practice']['sales'])} practice questions, {len(c['glossary'])} glossary terms.")
    if problems:
        print("Problems:"); [print(" -", p) for p in problems]; sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
