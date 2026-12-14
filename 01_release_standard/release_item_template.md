# Release item template

*Quillmont Product Enablement · for Development · takes about 2 minutes per item · due at the sprint review*

Copy this block once for every change in a release. Fill in every line. The full rules are in [release_information_standard.md](release_information_standard.md).

**Short version:** write what a *client* will notice, not how it was built.

---

```
Sprint:              
Title:               
Module:              
Type:                
What changes:        
Who is affected:     
Breaking change:     
Action required:     
How to enable:       
Knowledge base impact: 
```

---

## What to write in each line

| Line | What to write | Good example | Avoid |
|---|---|---|---|
| **Sprint** | The sprint in which the change was built | *S15* | Leaving it empty |
| **Title** | The change in plain words, as a client would describe it | *Download several reports at once in the client portal* | *Perf calc: MWR per sub-portfolio* |
| **Module** | One of: Reporting, Performance, Data feeds, Client portal, Fees, Compliance | *Client portal* | Leaving it empty |
| **Type** | Feature, Improvement, Fix or Breaking change | *Improvement* | Inventing new types |
| **What changes** | One to three sentences in client language, at least 60 characters | *Clients can select several reports in the client portal and download them together as one ZIP file.* | *Fixed rounding bug in fee calc (ticket FIN-482).* |
| **Who is affected** | Delivery, Sales, or both | *Delivery, Sales* | Leaving it empty |
| **Breaking change** | Always **yes** or **no** | *no* | Leaving it empty |
| **Action required** | Only if breaking: who must do what, and by when | *Client admins must ask their portal users to set up a second factor before 30 September 2026.* | *Please update* (no who, no date) |
| **How to enable** | "On by default", or where it is switched on | *Add the ESG section to a report template under Reporting > Templates.* | Leaving it empty |
| **Knowledge base impact** | The article to update (for example KB-05), or **new** | *KB-07* | *Not sure* |

## Three rules to remember

1. **Client language.** No ticket numbers (like ABC-123) and no internal terms such as *refactor*, *endpoint*, *service*, *calc*, *DB*, *hotfix* or *API*.
2. **Breaking changes are never implicit.** If someone must act, say **yes** and write the action and the date.
3. **Long enough to stand alone.** "What changes" should be understandable in a brief without a follow-up question.

## Short notice? Use the fast track

If a change is added during the preparation sprint (fewer than 10 working days before go-live), fill in the lines from Sprint to Action required at least 3 working days before go-live. *How to enable* and *Knowledge base impact* can follow within 5 working days after go-live.

## Filled-in example

```
Sprint:              S12
Title:               Download several reports at once in the client portal
Module:              Client portal
Type:                Feature
What changes:        Clients can select several reports in the client portal and
                     download them together as one ZIP file.
Who is affected:     Delivery, Sales
Breaking change:     no
Action required:     (not needed, not breaking)
How to enable:       On by default for all portal users.
Knowledge base impact: KB-07
```
