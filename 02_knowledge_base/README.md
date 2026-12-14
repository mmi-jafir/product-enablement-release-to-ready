# 2. Knowledge base

**Question:** is the knowledge client-facing teams rely on up to date with every release, and how do they hear about each release?

## What is here

| File or folder | What it is |
|---|---|
| [`kb/`](kb/) | 12 short help articles. Each has an owner, a review date and the release it covers |
| [`glossary.md`](glossary.md) | The single source of truth for words: 23 terms with German equivalents, plus the word lists the checks use |
| [`health_check.py`](health_check.py) | Compares the articles with the releases |
| [`results/knowledge_health_report.md`](results/knowledge_health_report.md) | The result, with a task list and the upcoming client deadlines |
| [`release_digest/`](release_digest/) | The AI step: a half-page digest for every release |
| [`release_briefs/`](release_briefs/) | The September briefs for Delivery and Sales |
| [`prompts/`](prompts/) | The prompt used for the briefs |

## Health check

```
python 02_knowledge_base/health_check.py                     # as of 14 September 2026
python 02_knowledge_base/health_check.py --as-of 2026-08-31  # any other date
```

Four checks: not updated for a release, missing article, review overdue, no owner. Each task is labelled **do first** (breaking changes and changes clients notice) or **can wait**.

**Result as of 14 September 2026: 7 of 12 articles are healthy.** The most urgent finding: KB-08 still describes login without two-factor login, although clients must set it up by 30 September 2026. Its review date looks fine (next review in 2027); only the comparison with the releases shows the gap.

Each article has two dates: `covers_version` is the last release whose changes are included; `last_reviewed` is the last full check of the whole article.

## Release digest (AI step)

```
python 02_knowledge_base/release_digest/draft_release_digest.py --release 2026.19   # drafts with Claude, needs an API key
python 02_knowledge_base/release_digest/draft_release_digest.py --offline           # re-checks the saved digests, no key
```

1. **Collect (code):** the release's items that passed the quality gate, and the help articles they name.
2. **Draft (Claude):** a half-page digest for Delivery and Sales, following the [tone guide](../01_release_standard/tone_guide.md) and the glossary.
3. **Check (code):** 11 checks. Every item is mentioned, no item number is invented, every date matches the data, no internal, promise or blame words, the breaking change comes first, and no reader is sent to an outdated article.
4. **Review (person):** a person edits and approves. Edits are checked again.

The API key goes into `.env` (see [`.env.example`](../.env.example)), which is never committed.

**Status of the examples:** the two digests in [`release_digest/output/`](release_digest/output/) were drafted with Claude in a chat using the script's prompt, then checked by the script and reviewed. Their files say so. Running the script with an API key replaces them with direct script output.
