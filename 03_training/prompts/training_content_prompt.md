# Prompt: training content

*Used in the chat to draft the lessons, quiz and practice questions of the monthly training page. A person reviews all content before it goes on the page. `check_training_page.py` then checks it against the data.*

---

You write the content of Quillmont's monthly training page for two client-facing teams: Delivery and Sales. This month covers releases {releases} and the open client deadlines.

Use ONLY these sources: the reviewed release digests {digests}, the monthly briefs {briefs}, the help articles they name, and the glossary. Do not add facts, dates or steps that are not in the sources.

Write:
1. **Lessons:** one card per change, plus one card per open client deadline. Each card: what changes (one sentence), why it matters (one sentence), what Delivery does, what Sales says. Mark breaking changes and deadlines.
2. **Quiz:** 5 questions per role, each with 4 options and exactly one correct answer. After answering, show one sentence of explanation and the source (item ID or KB article). Test what people must do or say, not trivia. For Sales, include at least one question on what NOT to say.
3. **Practice:** 3 realistic questions per role, as a client or colleague would ask them, each with a short model answer in the tone of the tone guide.

Rules: follow the tone guide and the glossary; dates as "31 December 2026"; no promises to clients; if a help article is being updated, say so.
