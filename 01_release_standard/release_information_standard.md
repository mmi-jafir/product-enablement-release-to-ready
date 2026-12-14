# Release Information Standard

*Quillmont Product Enablement · Version 1.0 · in use from release 2026.16*

## Why this standard exists

Every two weeks, a new release brings changes that Delivery, Sales and the knowledge base must absorb, sometimes in a short time. When release information always has the same shape, everyone downstream can work with it straight away: no follow-up questions, no rework, and client-facing teams are ready by go-live.

## Release rhythm

Development works in two-week sprints. A change is built in one sprint and goes live on the Monday after the next sprint.

| Sprint N (build) | Sprint N+1 (test and prepare) | Monday after sprint N+1 |
|---|---|---|
| Development builds the change and writes the release item with the [template](release_item_template.md) | Testing. Product Enablement runs the quality gate, sends the release digest and updates the knowledge base | Go-live |

Every sprint is the build sprint of one release and the preparation sprint of the one before.

## Who does what

| Step | Development | Product Management | Product Enablement | Delivery and Sales |
|---|---|---|---|---|
| Write the release item | **Writes** (by the sprint review) | Reviews scope | Supports with the template | |
| Check it against this standard | Completes open points | | **Runs the quality gate** | |
| Update the knowledge base | Answers questions | | **Updates and owns** | Review their articles |
| Inform client-facing teams | | Explains the why | **Sends the release digest; writes monthly briefs; runs training** | **Get ready before go-live** |

## What every release item contains

| Field | What to write | Full standard | Fast track minimum |
|---|---|:---:|:---:|
| Title | The change in plain words, as a client would describe it | ✓ | ✓ |
| Module | One of: Reporting, Performance, Data feeds, Client portal, Fees, Compliance | ✓ | ✓ |
| Type | New feature, Improvement, Fix or Breaking change | ✓ | ✓ |
| What changes | One to three sentences in client language | ✓ | ✓ |
| Who is affected | Delivery, Sales, or both | ✓ | ✓ |
| Breaking change | Always state **yes** or **no** | ✓ | ✓ |
| Action required | If breaking: who must do what, and by when | ✓ | ✓ |
| How to enable | On by default, or where it is switched on | ✓ | after go-live |
| Knowledge base impact | The article to update (KB number), or "new" | ✓ | after go-live |

## Writing rules

1. **Client language.** Describe what a user will notice, not how it was built. No ticket numbers and no internal terms (for example *refactor*, *endpoint*, *service*).
2. **Breaking changes are never implicit.** If users or Delivery must act, say yes, and state the action and the date.
3. **Long enough to be understood.** "What changes" has at least 60 characters, so it can stand on its own in a digest.

## Timeline

Lead time = working days (Monday to Friday) from the day the information is received to go-live. It is decided for each item.

| Situation | Lead time | Track | What is due when |
|---|---|---|---|
| Item written by the build sprint's review | 10 working days or more | **Standard** | All fields complete at the build sprint's review |
| Change added during the preparation sprint | Less than 10 working days | **Fast track** | Minimum fields at least 3 working days before go-live; the rest within 5 working days after go-live |

The fast track exists because short-notice changes happen. It keeps what client-facing teams need on day one, and lets the rest follow. The [3-day playbook](fast_track_playbook.md) describes how Product Enablement handles it.

## Definition of done

A release is **ready for clients** when:

- [ ] every release item passes the quality gate (full standard, or fast track minimum)
- [ ] every affected knowledge base article is updated, and every "new" article exists
- [ ] Delivery and Sales have the reviewed release digest
- [ ] every breaking change is in the next monthly brief and training

## Keeping the standard alive

The quality gate results show which fields are most often open. Product Enablement reviews them once a month with Development and adjusts the template or the guidance, not the people.
