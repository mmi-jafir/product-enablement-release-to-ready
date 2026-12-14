# 1. Release standard

**Question:** what must release information look like so that client-facing teams can use it straight away, even at short notice?

## What is here

| File | What it is |
|---|---|
| [`release_information_standard.md`](release_information_standard.md) | The one-page standard: release rhythm, who does what, nine fields, writing rules, timeline, definition of done |
| [`release_item_template.md`](release_item_template.md) | The fill-in template for Development, with good and bad examples |
| [`tone_guide.md`](tone_guide.md) | How to write for Development, Delivery, Sales and clients, with one change written four ways |
| [`fast_track_playbook.md`](fast_track_playbook.md) | What Product Enablement does when only about 3 days are left |
| [`quality_gate.py`](quality_gate.py) | Checks every release item against the standard |
| [`results/quality_gate_report.md`](results/quality_gate_report.md) | The result |

## How to run

```
python 01_release_standard/quality_gate.py                    # all releases, writes the report
python 01_release_standard/quality_gate.py --release 2026.19  # one release on screen
```

Python 3.8 or newer, nothing to install. The list of internal words comes from the [glossary](../02_knowledge_base/glossary.md).

## Result

| Phase | Releases | Items ready |
|---|---|---|
| Before the template | 2026.14 to 2026.15 | 2 of 6 (33%) |
| Template in use, on time | 2026.16 to 2026.18 | 8 of 9 (89%) |
| At short notice (fast track) | 2026.19 | 3 of 3 with the minimum information |

The most common open point was "who is affected" (3 items). The priority list puts the breaking change without an action (R14-2) first.
