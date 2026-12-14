# Fast-track playbook: ready in 3 days

*Quillmont Product Enablement · one page · used when changes are added during the preparation sprint*

## When to use it

A change arrives fewer than 10 working days before go-live (fast track, see the [standard](release_information_standard.md)). Often only about 3 working days are left. This page turns that into a fixed routine.

**Goal:** client-facing teams have what they need on day one. Everything else follows within 5 working days after go-live.

## The three days

| Day | Goal | What Product Enablement does | Using |
|---|---|---|---|
| **1 · Sort** | Know what matters | Run both checks. Sort every point into **before go-live** / **do first** or **can wait** (the labels in the two reports). Ask Development only about the points that matter now. | `quality_gate.py --release <release>`, `health_check.py` |
| **2 · Prepare** | Have the right words ready | Draft the release digest with "likely client questions", check it, review it. Fix only the knowledge base tasks marked "do first". | `draft_release_digest.py --release <release>`, the knowledge base |
| **3 · Brief** | People are ready | 30-minute briefing for Delivery and Sales with the digest. Final run of both checks. Send the list of what follows after go-live, with dates. | The reviewed digest, the "can wait" list |

## What goes first

1. **Breaking changes:** who must act, by when.
2. **Changes clients will notice:** what to say.
3. **Knowledge base articles linked to this release.**

Everything else (overdue reviews of unrelated articles, missing owners, "how to enable" details) waits until after go-live.

## "Ready enough" checklist

- [ ] every change has the fast-track minimum (quality gate: ready)
- [ ] every breaking change has an action and a date
- [ ] Delivery and Sales have the reviewed digest and know what to say
- [ ] the "can wait" points have a due date

## Example: release 2026.19

Three changes were added on **Tuesday 8 September**; go-live was **Monday 14 September**, 4 working days later.

| | Date | Result |
|---|---|---|
| Day 1 | Wed 9 Sep | Quality gate: all 3 changes meet the fast-track minimum. "Can wait": how to enable (2 changes) and knowledge base impact (3 changes), due by 21 September. |
| Day 2 | Thu 10 Sep | Release digest drafted, checked and reviewed. |
| Day 3 | Fri 11 Sep | Delivery and Sales briefed; follow-up list sent. |

Results come from [`results/quality_gate_report.md`](results/quality_gate_report.md).

## Afterwards

Within 5 working days after go-live, the "can wait" points are completed together with Development. In the monthly review, look at why changes came at short notice. The aim is fewer short-notice changes, not blame.
