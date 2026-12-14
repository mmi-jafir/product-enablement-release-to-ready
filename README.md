# Release to Ready: Product Enablement for Two-Week Releases

**Every two weeks, a new release brings changes that Delivery, Sales and the knowledge base must absorb, sometimes in a short time. This project shows how a consistent release format, a clear rhythm and AI-supported knowledge work get client-facing teams ready by go-live.**

It is demonstrated on Quillmont, a fictional wealth-reporting software company for family offices and private banks.

![The September training page](03_training/training_page.png)

## The business problem

- Quillmont releases every two weeks. Delivery and Sales must understand each change before clients see it.
- Release information arrives in different shapes: sometimes complete, sometimes technical, sometimes at short notice.
- Help articles drift out of date, and nobody notices until a client asks.

## What I built

```mermaid
flowchart LR
    A["Build sprint<br/>Development writes<br/>release items"] --> B["Quality gate<br/>(code)"]
    B --> C["Release digest<br/>Claude drafts, code checks,<br/>a person reviews"]
    B --> D["Health check<br/>(code)"]
    D --> E["Knowledge base<br/>updates"]
    C --> F["Go-live<br/>every two weeks"]
    E --> F
    F --> G["Monthly brief<br/>and training"]
```

| Part | What it does |
|---|---|
| [1. Release standard](01_release_standard/) | One format for every change, a quality gate that checks it, a tone guide for each audience, and a 3-day playbook for short notice |
| [2. Knowledge base](02_knowledge_base/) | 12 help articles, a glossary that the checks read, a health check, and an AI step that drafts a digest for every release |
| [3. Training](03_training/) | A monthly training page for Delivery and Sales, checked against the data, and a training series plan |
| [Presentation](presentations/) | A 10-slide walkthrough of the whole project |

**Rhythm:** a change is built in one sprint and goes live on the Monday after the next sprint. That gives Product Enablement one full sprint to prepare. Changes that come at short notice use a fast track.

## Results

| What | Result |
|---|---|
| Release items ready, before the template (2026.14 to 2026.15) | **2 of 6** (33%) |
| Release items ready, template in use (2026.16 to 2026.18) | **8 of 9** (89%) |
| Short-notice release (2026.19, 4 working days) | **3 of 3** with the minimum information before go-live |
| Help articles up to date (14 September 2026) | **7 of 12** |
| Most urgent finding | KB-08 still describes login without two-factor login; clients must set it up by **30 September 2026**. The article's review date looked fine. |
| Release digests | Pass all code checks: 11 of 11 (2026.18) and 10 of 10 (2026.19) |

## What if there are only 3 days?

Release 2026.19: three changes arrived on Tuesday 8 September, and go-live was Monday 14 September. The [3-day playbook](01_release_standard/fast_track_playbook.md):

1. **Sort:** run the quality gate and the health check, then split everything into "before go-live" and "can wait".
2. **Prepare:** draft the release digest with likely client questions, check it, review it.
3. **Brief:** 30 minutes with Delivery and Sales, and a dated list of what follows after go-live.

## Explore in 3 minutes

1. [The release standard](01_release_standard/release_information_standard.md): one page.
2. [The quality gate report](01_release_standard/results/quality_gate_report.md): results by phase, priority list.
3. [The knowledge base health report](02_knowledge_base/results/knowledge_health_report.md): what to fix first.
4. [A release digest](02_knowledge_base/release_digest/output/2026.18_digest.md) and [its checks](02_knowledge_base/release_digest/output/check_results.md).
5. [The training page](03_training/training_environment.html): download it and open it in a browser.
6. [The walkthrough deck](presentations/release_to_ready.pdf): 10 slides, the whole project in 2 minutes.

## Tools, and why

| Tool | Why |
|---|---|
| Python, standard library only | Anyone can run the checks without installing anything |
| Claude (Sonnet 5.5) | Drafts text where words matter: digests, briefs, training content |
| Code checks on every AI text | Numbers by code, words by AI: dates, item numbers and words are checked, a person approves |
| Markdown and one HTML file | Readable on GitHub; the training page works offline |

## How to run

```
python 01_release_standard/quality_gate.py
python 02_knowledge_base/health_check.py
python 02_knowledge_base/release_digest/draft_release_digest.py --offline
python 03_training/check_training_page.py
```

Python 3.8 or newer. Drafting a new digest needs a Claude API key in `.env` (see [`.env.example`](.env.example)); everything else runs without one.

## Limitations

- **Synthetic data with designed patterns.** Quillmont is fictional. The project demonstrates a method, not a real finding.
- **The example digests** were drafted with Claude in a chat using the script's exact prompt, then checked by the script and reviewed. A run with an API key replaces them with direct script output.
- **All AI text comes from one provider (Claude).** It is checked by code and approved by a person, not by a second model.
- **Working days** count Monday to Friday; public holidays are ignored.
- **The training page is static.** Quiz and practice answers are written in advance.

## Next steps

- A live AI practice partner on the training page.
- Run the digest step automatically after each sprint review.
- Measure after release: which questions still reach Support? That is the job of my other project, [From Gap to Impact](https://github.com/mmi-jafir/product-enablement-gap-to-impact), which finds and closes knowledge gaps after release.

> *After release, I find and close the gaps. Before release, I stop them from forming.*

---

Built with AI assistance (Claude). All numbers are computed by the scripts in this repository.
