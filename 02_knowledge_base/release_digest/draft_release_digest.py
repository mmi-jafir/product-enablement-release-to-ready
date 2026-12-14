#!/usr/bin/env python3
"""
Release digest: the AI step of Release to Ready (Quillmont Product Enablement).

WHAT IT DOES
    1. Collect  (code)   the release's items that passed the quality gate, plus
                         the help articles they name
    2. Draft    (Claude) a half-page digest for Delivery and Sales
    3. Check    (code)   facts, item numbers, dates, words and structure
    4. Save     (code)   output/<release>_digest.md, marked "waiting for review"
                         or "needs changes"; results in output/check_results.md
    5. Review   (person) read and edit the digest, then set  status: reviewed

HOW TO RUN
    python 02_knowledge_base/release_digest/draft_release_digest.py --release 2026.19
        drafts a new digest with Claude (needs an API key, see below)
    python 02_knowledge_base/release_digest/draft_release_digest.py --offline
        re-checks the saved digests without calling Claude (no key needed);
        run it after every edit, so edits cannot break the facts

API KEY
    Put ANTHROPIC_API_KEY=... in a file called .env at the top of the repo
    (see .env.example). .env is never committed (.gitignore).
    Standard library only: the call uses urllib.

WHY CODE CHECKS THE AI
    Numbers by code, words by AI. Claude writes the text; code makes sure every
    item is there, nothing is invented, every date matches the data, and the
    words follow the glossary and the tone guide. A person decides.
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "01_release_standard"))
from quality_gate import evaluate, glossary_words, word_pattern, GLOSSARY, TICKET_PATTERN  # noqa: E402
sys.path.insert(0, str(ROOT / "02_knowledge_base"))
from health_check import read_article  # noqa: E402  (same article reader as the health check)

KB_DIR = ROOT / "02_knowledge_base" / "kb"
TONE_GUIDE = ROOT / "01_release_standard" / "tone_guide.md"
PROMPT = HERE / "prompts" / "release_digest_prompt.md"
OUTPUT = HERE / "output"

MODEL = "claude-sonnet-5-5"
API_URL = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com") + "/v1/messages"
MAX_WORDS = 350
AI_START, AI_END = "<!-- ai-text:start -->", "<!-- ai-text:end -->"

INTERNAL = word_pattern(glossary_words("Words to use instead"))
PROMISES = word_pattern(glossary_words("Words to avoid in client-facing text"))
BLAME = word_pattern(glossary_words("Words to avoid in internal text"))
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


# ----------------------------------------------------------------------------
# 1. Collect
# ----------------------------------------------------------------------------
def long_date(d: date) -> str:
    return f"{d.day} {d.strftime('%B %Y')}"


def collect(release: str) -> dict:
    releases, results = evaluate()
    rel = next((r for r in releases if r["release"] == release), None)
    if rel is None:
        sys.exit(f"Release {release} not found in data/releases.csv")
    res = [x for x in results if x["item"]["release"] == release]
    ready = [x for x in res if x["ready"]]
    not_ready = [x for x in res if not x["ready"]]
    go_live = date.fromisoformat(rel["go_live"])

    # Every date the digest may mention: go-live, follow-up dates, dates in the item texts
    allowed = {go_live}
    for x in res:
        if x["due_after"]:
            allowed.add(x["due_after"])
        for field in ("what_changes", "action_required", "how_to_enable"):
            for m in re.findall(rf"\b(\d{{1,2}} (?:{MONTHS}) \d{{4}})\b", x["item"][field]):
                allowed.add(datetime.strptime(m, "%d %B %Y").date())

    article_ids = sorted({x["item"]["kb_impact"] for x in ready if x["item"]["kb_impact"].startswith("KB-")})

    # Is a named article already updated for this release? (same rule as the health check)
    order = {r["release"]: i for i, r in enumerate(releases)}
    outdated = set()
    for kid in article_ids:
        art = read_article(KB_DIR / f"{kid}.md")
        if order[art["covers_version"]] < order[release]:
            outdated.add(kid)
    return dict(outdated_articles=outdated, release=release, go_live=go_live, ready=ready, not_ready=not_ready,
                fast_track=any(x["track"] == "Fast track" for x in ready),
                breaking=[x["item"]["item_id"] for x in ready if x["item"]["breaking_change"].lower() == "yes"],
                allowed_dates=allowed, article_ids=article_ids,
                all_articles={p.stem for p in KB_DIR.glob("KB-*.md")})


def describe_items(data: dict) -> str:
    lines = []
    for x in data["ready"]:
        it = x["item"]
        follow = f"to follow after go-live, by {long_date(x['due_after'])}" if x["due_after"] else ""
        lines.append(
            f"- {it['item_id']}: {it['title']}\n"
            f"  Module: {it['module']} | Type: {it['type']} | Who is affected: {it['who_is_affected']}\n"
            f"  What changes: {it['what_changes']}\n"
            f"  Breaking change: {it['breaking_change']}"
            + (f" | Action required: {it['action_required']}" if it["action_required"] else "") + "\n"
            f"  How to enable: {it['how_to_enable'] or follow}\n"
            f"  Knowledge base impact: {it['kb_impact'] or follow}"
            + (" (not yet updated for this change)" if it["kb_impact"] in data["outdated_articles"] else ""))
    return "\n".join(lines)


def describe_articles(data: dict) -> str:
    parts = []
    for kid in data["article_ids"]:
        text = (KB_DIR / f"{kid}.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
        parts.append(f"[{kid}]\n{text}")
    return "\n\n".join(parts) or "(none)"


def build_prompt(data: dict):
    template = PROMPT.read_text(encoding="utf-8")
    system = template.split("## System", 1)[1].split("## Message", 1)[0].strip()
    message = template.split("## Message", 1)[1].strip()
    system = system.replace("{tone_guide}", TONE_GUIDE.read_text(encoding="utf-8")) \
                   .replace("{glossary}", GLOSSARY.read_text(encoding="utf-8"))
    message = (message.replace("{release}", data["release"])
                      .replace("{go_live}", long_date(data["go_live"]))
                      .replace("{fast_track}", "yes" if data["fast_track"] else "no")
                      .replace("{items}", describe_items(data))
                      .replace("{articles}", describe_articles(data)))
    return system, message


# ----------------------------------------------------------------------------
# 2. Draft (the only step that calls AI)
# ----------------------------------------------------------------------------
def api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"')
    if not key:
        sys.exit("No API key. Add ANTHROPIC_API_KEY to .env (see .env.example), "
                 "or use --offline to check the saved digests.")
    return key


def draft_with_claude(system: str, message: str) -> str:
    body = json.dumps({"model": MODEL, "max_tokens": 1200, "system": system,
                       "messages": [{"role": "user", "content": message}]}).encode()
    request = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "content-type": "application/json", "x-api-key": api_key(),
        "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(request, timeout=120) as response:
        reply = json.load(response)
    return "".join(block.get("text", "") for block in reply["content"]).strip()


# ----------------------------------------------------------------------------
# 3. Check (code)
# ----------------------------------------------------------------------------
def section(text: str, heading: str) -> str:
    parts = text.split(f"## {heading}", 1)
    return parts[1].split("\n## ", 1)[0] if len(parts) > 1 else ""


def check(ai_text: str, data: dict) -> list:
    """Returns a list of (check name, passed, note)."""
    results = []
    ready_ids = {x["item"]["item_id"] for x in data["ready"]}

    needed = ["For Delivery", "For Sales"] + (["Likely client questions"] if data["fast_track"] else [])
    missing = [h for h in needed if f"## {h}" not in ai_text]
    results.append(("All sections present", not missing, ", ".join(missing) or "ok"))

    found_ids = set(re.findall(r"\bR\d+-\d+\b", ai_text))
    results.append(("Every item mentioned", ready_ids <= found_ids,
                    ", ".join(sorted(ready_ids - found_ids)) or "ok"))
    results.append(("No invented item numbers", found_ids <= ready_ids,
                    ", ".join(sorted(found_ids - ready_ids)) or "ok"))

    year = data["go_live"].year
    bad_dates = []
    for d, m, y in re.findall(rf"\b(\d{{1,2}}) ({MONTHS})(?: (\d{{4}}))?\b", ai_text):
        when = datetime.strptime(f"{d} {m} {y or year}", "%d %B %Y").date()
        if when not in data["allowed_dates"]:
            bad_dates.append(f"{d} {m} {y}".strip())
    for iso in re.findall(r"\b\d{4}-\d{2}-\d{2}\b", ai_text):
        if date.fromisoformat(iso) not in data["allowed_dates"]:
            bad_dates.append(iso)
    results.append(("Every date matches the data", not bad_dates, ", ".join(bad_dates) or "ok"))

    kb_found = set(re.findall(r"\bKB-\d{2}\b", ai_text))
    results.append(("Help articles exist", kb_found <= data["all_articles"],
                    ", ".join(sorted(kb_found - data["all_articles"])) or "ok"))

    # A digest must not send readers to an article that does not include the change yet
    stale = []
    for kid in data["outdated_articles"] & kb_found:
        if any(kid in line and "being updated" not in line for line in ai_text.splitlines()):
            stale.append(kid)
    results.append(("Outdated help articles marked 'being updated' (health check)", not stale,
                    ", ".join(sorted(stale)) or "ok"))

    internal = sorted({m.lower() for m in INTERNAL.findall(ai_text)} | set(TICKET_PATTERN.findall(ai_text)) - set(kb_found))
    results.append(("No internal words or ticket numbers (glossary)", not internal, ", ".join(internal) or "ok"))

    client_text = section(ai_text, "For Sales") + section(ai_text, "Likely client questions")
    promises = sorted({m.lower() for m in PROMISES.findall(client_text)})
    results.append(("No promise words for clients (glossary)", not promises, ", ".join(promises) or "ok"))

    blame = sorted({m.lower() for m in BLAME.findall(ai_text)})
    results.append(("No blame words (glossary)", not blame, ", ".join(blame) or "ok"))

    if data["breaking"]:
        delivery = section(ai_text, "For Delivery").strip()
        first_line = delivery.splitlines()[0] if delivery else ""
        ok = all(b in first_line for b in data["breaking"])
        results.append(("Breaking change comes first for Delivery (tone guide)", ok,
                        "ok" if ok else "start the Delivery section with " + ", ".join(data["breaking"])))

    words = len(re.findall(r"\b\w[\w'-]*\b", ai_text))
    results.append((f"At most {MAX_WORDS} words", words <= MAX_WORDS, f"{words} words"))
    return results


# ----------------------------------------------------------------------------
# 4. Save
# ----------------------------------------------------------------------------
def read_digest(path: Path):
    text = path.read_text(encoding="utf-8")
    front = {}
    for line in text.split("---", 2)[1].strip().splitlines():
        key, _, value = line.partition(":")      # empty values are allowed
        front[key.strip()] = value.strip()
    ai_text = text.split(AI_START, 1)[1].split(AI_END, 1)[0].strip()
    return front, ai_text


def write_digest(data: dict, ai_text: str, front: dict, passed: bool):
    if front.get("status") != "reviewed" or not passed:
        front["status"] = "waiting for review" if passed else "needs changes"
    label = ("*Drafted with AI (Claude) and reviewed by a person.*" if front["status"] == "reviewed"
             else "*Drafted with AI (Claude). Not yet reviewed by a person: do not share.*")
    follow = [f"- {x['item']['item_id']} {x['item']['title']}: open points to complete together with Development"
              for x in data["not_ready"]]
    sources = [x["item"]["item_id"] for x in data["ready"]] + data["article_ids"]
    text = ("---\n" + "\n".join(f"{k}: {v}" for k, v in front.items()) + "\n---\n\n"
            f"# Release {data['release']} · go-live {long_date(data['go_live'])}\n\n{label}\n\n"
            f"{AI_START}\n{ai_text}\n{AI_END}\n\n"
            + ("## Information to follow\n\n" + "\n".join(follow) + "\n\n" if follow else "")
            + f"*Sources: {', '.join(sources)}. Checks: [check_results.md](check_results.md).*\n")
    (OUTPUT / f"{data['release']}_digest.md").write_text(text, encoding="utf-8")


def write_check_results(all_results: dict):
    lines = ["# Digest check results", "",
             "*Written by `draft_release_digest.py`. The checks test what code can test; a person reviews the rest.*", ""]
    for release, (front, results) in sorted(all_results.items()):
        passed = sum(ok for _, ok, _ in results)
        lines += [f"## Release {release}", "",
                  f"Status: **{front['status']}** · drafted by: {front.get('drafted_by', '')} · "
                  f"{passed} of {len(results)} checks passed", "",
                  "| Check | Result | Note |", "|---|---|---|"]
        lines += [f"| {name} | {'pass' if ok else '**fail**'} | {note} |" for name, ok, note in results]
        lines.append("")
    (OUTPUT / "check_results.md").write_text("\n".join(lines), encoding="utf-8")


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Draft and check a release digest.")
    parser.add_argument("--release", help="the release to draft, e.g. 2026.19")
    parser.add_argument("--offline", action="store_true", help="re-check saved digests, no AI call")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)

    if not args.offline and not args.release:
        parser.error("give --release to draft a digest, or --offline to check the saved ones")

    if not args.offline:
        data = collect(args.release)
        if not data["ready"]:
            sys.exit(f"No items of {args.release} passed the quality gate yet; nothing to draft.")
        system, message = build_prompt(data)
        print(f"Asking {MODEL} to draft the digest for {args.release} ...")
        ai_text = draft_with_claude(system, message)
        front = {"release": args.release, "status": "", "drafted_by": f"{MODEL} via this script",
                 "drafted_on": date.today().isoformat(), "reviewed_by": "", "reviewed_on": ""}
        results = check(ai_text, data)
        write_digest(data, ai_text, front, all(ok for _, ok, _ in results))

    # Check every saved digest (after drafting, and in --offline mode)
    all_results = {}
    for path in sorted(OUTPUT.glob("*_digest.md")):
        front, ai_text = read_digest(path)
        if args.release and args.offline and front["release"] != args.release:
            continue
        data = collect(front["release"])
        results = check(ai_text, data)
        write_digest(data, ai_text, front, all(ok for _, ok, _ in results))
        all_results[front["release"]] = (front, results)
        failed = [n for n, ok, _ in results if not ok]
        print(f"{front['release']}: {front['status']}" + (f" (failed: {', '.join(failed)})" if failed else ""))
    write_check_results(all_results)


if __name__ == "__main__":
    main()
