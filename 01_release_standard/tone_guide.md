# Tone guide

*Quillmont Product Enablement · how to write for each audience · words and terms are in the [glossary](../02_knowledge_base/glossary.md)*

## The same facts, four ways

One change, written for each audience: *CSV v1 import format retired (R18-1)*.

| Audience | Tone | Example |
|---|---|---|
| **Development** (release item) | Factual, client language: what users notice, not how it was built | "The old CSV v1 import format will no longer be accepted after 31 December 2026." |
| **Delivery** (digest, brief) | Action first: who does what, by when, then the details | "Switch every custodian connection that still uses CSV v1 to CSV v2 before 31 December 2026." |
| **Sales** (digest, brief) | Value first: what clients notice and what to say; no promises | "Imports now use one modern format that also carries transaction fees." |
| **Clients** (through Delivery and Sales) | Calm and plain: what changes, and what, if anything, they need to do | "Nothing changes for you; we update the connection to your bank before the end of the year." |

## Rules for everyone

1. **Plain words.** Short sentences. Use the terms in the glossary; avoid the internal words listed there.
2. **Exact facts.** Dates, numbers and names exactly as in the release item. If something is not known yet, say when it follows.
3. **No promises to clients.** No "guarantee" or "definitely"; say what is available now.
4. **No blame.** Write "to complete together with Development" or "at short notice", never "late" or "missing from Development".
5. **Breaking changes first.** Whenever someone must act, say it at the top: who, what, by when.

## What code checks

The [quality gate](quality_gate.py) checks rule 1 in release items. The [digest check](../02_knowledge_base/release_digest/draft_release_digest.py) checks rules 1 to 5 in every release digest, as far as code can: internal and promise words, dates, item numbers, and that a breaking change comes first. A person reviews everything else.
