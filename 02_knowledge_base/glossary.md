# Glossary

*Quillmont Product Enablement · the single source of truth for words · owner: Product Enablement · reviewed every 6 months*

Everyone uses these terms the same way: Development in release items, Product Enablement in digests and articles, Delivery and Sales with clients. Two lists below are also **read by code**: the quality gate and the digest check use them, so a change here changes the checks.

## Product and process terms

| Term | What it means | German |
|---|---|---|
| Allocation effect | The part of a return that comes from how money was split across asset classes | Allokationseffekt |
| Breaking change | A change after which someone must act, by a date, or something stops working | Änderung mit Handlungsbedarf |
| Client group | A set of portfolios that belong together, for example one family | Mandantengruppe |
| Custodian bank | The bank that holds a client's assets and sends daily data | Depotbank |
| Custodian connection | The set-up that imports one custodian bank's files into Quillmont | Depotbank-Anbindung |
| ESG rating | A rating of how a holding scores on environmental, social and governance criteria | ESG-Rating |
| Fast track | The short-notice route: minimum information before go-live, the rest within 5 working days after | Schnellverfahren |
| Fee schedule | The rule that decides how much a client pays | Gebührenmodell |
| Go-live | The day a release reaches clients | Go-live |
| Guideline breach | A portfolio that breaks one of the client's investment guidelines | Richtlinienverstoß |
| Investment guideline | A rule agreed with a client, for example "at most 10% in one company" | Anlagerichtlinie |
| Money-weighted return (MWR) | The return of the client's money, including the timing of deposits and withdrawals | Kapitalgewichtete Rendite |
| Performance attribution | Explaining where a return came from, for example allocation and selection | Performance-Attribution |
| Release | The changes that go live together; one every two weeks | Release |
| Release digest | The half-page summary of one release for Delivery and Sales | Release-Übersicht |
| Release item | One change, described with the template | Release-Eintrag |
| Reporting currency | The currency in which all values of a report are shown | Berichtswährung |
| Selection effect | The part of a return that comes from the investments chosen within each asset class | Selektionseffekt |
| Sprint | Two weeks of development work | Sprint |
| Sub-portfolio | A part of a client's wealth, for example by bank or family member | Teilportfolio |
| Tiered fees | Different percentages for different asset levels | Staffelgebühren |
| Time-weighted return (TWR) | The return of the investments, without the effect of deposits and withdrawals | Zeitgewichtete Rendite |
| Two-factor login | Logging in with a password plus a second step, such as an app code | Zwei-Faktor-Anmeldung |

## Words to use instead

Internal words that clients and client-facing teams should not see. *Read by `quality_gate.py` and `draft_release_digest.py`.*

| Avoid | Use instead |
|---|---|
| refactor, refactored, refactoring | say what the user notices, for example "faster" or "improved" |
| service, services | the name of the feature |
| endpoint, endpoints | connection |
| API | connection or interface |
| calc | calculation |
| DB | data |
| hotfix | fix |
| bug | issue, for example "fixed an issue with rounding" |

## Words to avoid in client-facing text

Promises nobody can keep. *Read by `draft_release_digest.py` (Sales section and client questions).*

| Avoid | Why |
|---|---|
| guarantee, guaranteed | Only contracts guarantee |
| promise | Dates and features can change |
| definitely, certainly | Sounds like a promise |
| risk-free | Never true for investments |

## Words to avoid in internal text

The process is shared; nobody is blamed. *Read by `draft_release_digest.py`.*

| Avoid | Use instead |
|---|---|
| late | at short notice |
| fault, blame | what to complete together |
