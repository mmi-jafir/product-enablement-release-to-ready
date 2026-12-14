# Data

Synthetic data for **Quillmont**, a fictional company. The patterns in it were designed to demonstrate the method.

## Quillmont in brief

- Munich-based software company for family offices and private banks.
- Its product creates client reports on wealth, performance and fees.
- Modules: Reporting, Performance, Data feeds (custodian bank imports), Client portal, Fees, Compliance (investment guidelines).
- Development works in two-week sprints and releases every two weeks.
- A change is built in one sprint and goes live on the Monday after the next sprint.
- Delivery sets up and runs Quillmont for clients; Sales talks to clients.
- Product Enablement turns release information into knowledge and training.

## Files

| File | One row is | Rows |
|---|---|---:|
| [`sprints.csv`](sprints.csv) | A two-week sprint: dates, the release it builds, the release it prepares | 7 (S12 to S18) |
| [`releases.csv`](releases.csv) | A release: build sprint, preparation sprint, go-live, whether the template was in use | 6 (2026.14 to 2026.19) |
| [`release_items.csv`](release_items.csv) | One change, as Development described it, with the sprint it was built in and the date the information was received | 18 (three per release) |

`release_items.csv` uses the fields of the [release item template](../01_release_standard/release_item_template.md). Empty fields and internal wording in releases 2026.14 and 2026.15 are deliberate: they show the situation before the template.
