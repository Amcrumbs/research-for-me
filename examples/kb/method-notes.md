# Method notes

How research went: what found the key evidence, what was missed, which queries worked.
Read before planning a run. A note seen twice moves to Rules. Keep this file under ~60 lines.

## Rules

## Recent notes
- 2026-12-06 · webhook-receive: Decisive evidence came from L1 official docs (Stripe/PG16). The most important limitation (Stripe: "two separate Event objects" → deduplicating by event id alone is not enough) surfaced only at step 7, "ask whether the source limits the conclusion"; the gatherer read the full page and still did not extract it → always do this step.
- 2026-12-06 · If a gatherer file has a `## ` heading before the evidence, `kb.py check --evidence-only` reports "no evidence blocks"; either require `### ` headings only in the brief, or change `## ` to `### ` before checking.
- 2026-12-06 · `gh search code` on generic patterns (SKIP LOCKED webhook) mostly returns small projects, low signal; naming mature projects directly (dj-stripe, procrastinate) and reading their code is faster.
- 2026-12-06 · pdf-redaction: decisive evidence came from L3 `gh search issues "redact" --repo <lib> --sort reactions` (silent "box drawn, text survives" bugs) + the arXiv abstract (removed text still leaks via glyph positions). L1 gatherer burned its budget on one docs site; give it fewer, ranked URLs.
- 2026-12-06 · Gatherer lens files must NOT use `## ` sub-headers: `kb.py check --evidence-only` reads only up to the first `## `, so L1 showed "0 evidence blocks" though quotes were fine.
- 2026-12-06 · Reviewer pass found a hidden network call by reading library source (Presidio auto-downloads spaCy models in load()); for "offline" requirements, grep dependencies for download/urlopen.
