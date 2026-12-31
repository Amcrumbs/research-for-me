# KB entry format

One topic per file: `$KB/topics/<slug>.md` (sub-folders allowed, e.g. `topics/pdf/redaction.md`). No date in the file name. Write the content in the user's language; keep the frontmatter keys, the `## ` section headers and the evidence labels exactly as below — `kb.py` parses them.

## Template

```markdown
---
title: Short name of the topic
question: The question this entry answers, in one sentence
status: draft            # draft | used | trusted | stale | retired
created: 2026-12-05
verified_at: 2026-12-05  # last day the claims were checked against their sources
review_by: 2027-03-05    # when to check again (see volatility)
volatility: fast         # fast = 3 months, medium = 6, slow = 12
stack: [python3.12, pymupdf1]  # main parts, with major version where it matters
tags: [pdf, redaction, privacy]
confidence: medium       # low | medium | high — how sure the recommendation is
---
# Short name of the topic

## Answer
Three lines at most: what to do and why [E1].

## Approaches
| Approach | Who uses it (evidence) | Fits when | Known problems | Maturity |
|---|---|---|---|---|
| … | project-a ★12k [E2] | … | … [E3] | high |

## Recommendation
For which situation, and when not to use it. Separate facts [E#], estimates ("estimate:") and recommendations.

## Pitfalls and tests
- Pitfall → the test that would catch it [E#]

## Build notes
Key API calls and parameters, their defaults and gotchas, limits of each tool (what it cannot do) [E#].

## Evidence
### E1 · fact · 2026-12-05
Claim: one sentence the source supports
Source: https://… (a permalink for code: github.com/<o>/<r>/blob/<sha>/path#L10-L20)
Quote: "exact words from the source, max 40, on one line"

## Unknown
What was searched without an answer, channels not covered, claims left unverified.

## Used in
- 2026-12-10 · <project> · chose <approach> · result: worked / failed because …

## History
- 2026-12-05 · created (standard depth, run folder runs/2026-12-05-<slug>/)
```

## Rules
- **Required**: frontmatter `title, question, status, created, verified_at, review_by`; sections `## Answer`, `## Approaches`, `## Evidence`, `## Unknown`. `## Used in` and `## History` are added as soon as there is something to write.
- **Evidence header**: `### E<n> · <type> · <YYYY-MM-DD>` where type is `fact` (docs, specs, official statements), `code` (seen in source code), `user report` (someone says it happened to them), `vendor claim` (a maker describes its own product), or `estimate` (your inference — say why). Then `Claim:`, `Source:`, `Quote:` lines.
- **Cite** every sentence with a number, version, API name, star count or "X uses Y" by `[E#]`. Every evidence block should be cited at least once.
- **The quote must be on the page.** `kb.py check` opens each source and looks for the quote; fix or drop what it cannot find. For PDFs and pages that need JavaScript it cannot check — verify by hand.
- **review_by** from volatility: `fast` (3 months) for SDKs, cloud APIs, AI tools, pricing, young libraries; `medium` (6 months) for frameworks and mainstream libraries; `slow` (12 months) for standards, protocols, algorithms.
- **Status**: `draft` — researched, not yet used · `used` — used once and the outcome recorded · `trusted` — used at least twice without problems, or used once and its tests passed · `stale` — past review_by, contradicted, or the outcome went wrong · `retired` — no longer valid; keep the file and say what replaced it.
- **Self-contained**: never cite the run folder as evidence — readers of the KB do not have it. Copy the quote into an evidence block instead.
- **Size**: under ~200 lines. Raw notes stay in the run folder.
- **One entry per question.** Before creating a file, `kb.py search --kb-only` for an existing one and extend it instead.
