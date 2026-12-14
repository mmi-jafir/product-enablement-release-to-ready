# 3. Training

**Question:** how do client-facing teams learn what changed, without a training every two weeks?

![The training page](training_page.png)

**Try it live:** [open the training page](https://mmi-jafir.github.io/product-enablement-release-to-ready/03_training/training_environment.html) (works in any browser, on desktop and phone).

## What is here

| File | What it is |
|---|---|
| [`training_environment.html`](https://mmi-jafir.github.io/product-enablement-release-to-ready/03_training/training_environment.html) | The September training page: lessons, quiz, practice questions and glossary, for Delivery and for Sales. One file, works offline, light and dark mode |
| [`check_training_page.py`](check_training_page.py) | Checks the page against the data, the knowledge base and the glossary |
| [`training_series_plan.md`](training_series_plan.md) | The rhythm: a digest every release, a 30-minute training every month, office hours for breaking changes, a support review after 30 days |
| [`prompts/training_content_prompt.md`](prompts/training_content_prompt.md) | The prompt used to draft the content |

## How to use

Open the [live training page](https://mmi-jafir.github.io/product-enablement-release-to-ready/03_training/training_environment.html) and choose Delivery or Sales at the top. Or download `training_environment.html` and open it in a browser; it also works offline.

```
python 03_training/check_training_page.py
```

The check confirms that every date, item number and help article on the page exists in the data, that each quiz question has exactly one correct answer, that the glossary tab matches `glossary.md`, and that no promise or internal words slipped in.

The content was drafted with AI (Claude) from the reviewed digests, briefs, help articles and glossary, and reviewed by a person. The page is static; a live AI practice partner is the next step.
