# Test log

Each run: headless Claude Code (`claude -p`, Opus 5.5 main model), same prompt for baseline and skill, each run in its own isolated folder. "Baseline" = the user's normal setup without research-for-me (other research skills are available to it). Prompts ask for research before implementing and a conclusion in `answer.md`; no feature code.

## Round 1 — v0.1 (2026-12-05)
| Question | Variant | Minutes | Cost | Output | Notes |
|---|---|---|---|---|---|
| PDF redaction (Python CLI, offline) | baseline | 13 | $1.97 | answer 235 lines | 28 links: 22 open, 2 × 404 (Presidio pages), 4 × 403 |
| | skill v0.1 | 22 | $6.06 | answer 5 KB + KB entry 157 lines, 23 evidence | 20 links all open; 23/23 quotes found on the page; 4 gatherers all on Opus |

Both recommended rasterize → black out pixels → new PDF → OCR layer.

**Blind review** (reviewer did not know which was which; A = skill, B = baseline):

| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| skill | 3 | **5** (8/8 claims correct) | 4 | **5** |
| baseline | **4** | 4 (several small errors, hard to check) | **5** | 3 |

Reviewer slightly preferred the baseline: it gave first-version scope, CLI design, 9 test fixtures and concrete detector limits. Both missed: Presidio downloading spaCy models at runtime (breaks offline), XMP and thumbnails, hostile input files.

Test-harness problems found: subagent Bash denied (allow-list too narrow; the RTK hook rewrites `curl` to `rtk curl`).

## Changes → v0.2
- Standard depth: 2 gatherers (L1+L4, L2+L3) on a cheaper model; deep keeps one per lens.
- Check that subagents can run `gh`, otherwise the main agent runs the L2 searches.

## Round 2 — v0.2 (2026-12-05)
| Question | Variant | Minutes | Cost | Output | Notes |
|---|---|---|---|---|---|
| PDF redaction in a Node.js service (KB has the round-1 PDF entry) | baseline | 7 | $1.87 | answer 18.7 KB | |
| | skill v0.2 | 18 | $3.80 | answer 9.7 KB + new KB entry linked to the old one | KB reused: only the Node-specific part researched; old entry got a "related" history line; coordinator found a 2026 pdf.js CVE via security advisories |
| Webhook receiving (FastAPI + Postgres + Redis) | baseline | 6 | $1.40 | answer 18 KB | |
| | skill v0.2 | 21 | $4.20 | answer 6.3 KB + KB entry 160 lines, 25 evidence | 24/25 quotes found (1 page needs JavaScript); main agent corrected a gatherer's wrong "project has no X" claim by checking callers |

Gatherers ran on Sonnet as intended. Cost still 2–3× baseline.

## Changes → v0.3
- Concern matrix in the plan: parts of the solution × (correctness, limits, hostile input, hidden network access, performance numbers, licence, operations, testing).
- Reviewer pass before writing.
- Hand-off brief must be actionable: requirement → how, first version do / not yet, key APIs and gotchas, test fixtures.
- KB entry: new `## Build notes`; no citing the run folder; up to ~200 lines.
- Gatherers write evidence in KB format and self-check with `kb.py check --evidence-only` (moves fixing work to the cheaper model).
- `kb.py check` also finds quotes that docs sites ship only as JSON inside `<script>`.

## Round 2 — blind review of the webhook pair (A = baseline, B = skill v0.2; reviewer not told)
| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| baseline | **5** | 4 | **5** | 3 |
| skill v0.2 | 4 | 4 | 3 | **4** |

Reviewer preferred the baseline: it decided more for the developer (business-level idempotency: absolute values, refund-id keys, order row lock; retry schedule; dead-letter; 6-PR order; tests). Skill strengths: pinned-commit evidence, real precedents (Polar, Lago), "run a 30-day reconciliation right after release", proxies returning 2xx during deploys.
Skill error the quote check could not catch: the quote was on the page, but the summary dropped its condition ("~1 s loss with AOF everysec" written as Redis default; AOF is off by default). Also a design error: an e-mail dedupe key of order + type would block the second partial-refund e-mail.

## Round 3 — v0.3
| Question | Variant | Minutes | Cost | Notes |
|---|---|---|---|---|
| PDF redaction, same question again (KB has the round-1 entry, still fresh) | skill v0.3 | **2** | **$0.87** | no web search; answered from the KB entry (baseline from scratch: 13 min, $1.97) |

| PDF redaction, empty KB | skill v0.3 | 31 | $6.41 | KB entry 219 lines with Build notes; 31/31 quotes found; reviewer pass found the licence-clean pypdfium2 option and pytesseract temp-file leaks |

Problems in the empty-KB run: the two Sonnet gatherers made **126 and 92 tool calls** (budget 10–15), mostly `curl` + `grep` loops to get exact quotes; one gatherer wrote its lens files to a mangled path, so the main agent never saw them; 17 permission denials.

### Round 3 — blind review (A = round-1 baseline, B = skill v0.3 empty-KB run; reviewer not told, checked 8 claims each at the source)
| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| baseline | 3 | 4 | 4 | 3 |
| skill v0.3 | **4** | 4 | **5** | **4** |

First time the skill won. Reviewer: "requirement → how → test" table is what a developer needs; non-AGPL default stack; found hidden network calls (Presidio spaCy download, tldextract) and temp-file leaks that break "offline". Each output had 6/8 claims fully right and 2 flawed; both overstated the same paper finding.
Skill weaknesses: PII detection — which the skill itself called the biggest risk — got the least research (no warning that Presidio has no address entity; non-English postponed); misread an issue's conclusion. Missed by both: input size caps (a page at 300 DPI can be ~10 GB), OCRmyPDF, structure tree / alt text.
Note: one reviewer per pair, so scores are noisy (the same baseline got 4/4/5/3 against v0.1).

## Changes → v0.4
- Entailment check: a quote on the page is necessary, not sufficient — re-read load-bearing claims for dropped conditions, defaults vs. options, version limits.
- `kb.py find <url> <words>`: prints the page's exact sentences with those words (one call instead of download + grep loops). Prose ranks before JSON fragments.
- Hard budget: 20 tool calls per gatherer, then return with a list of uncovered plan rows.
- Gatherers `ls` their output path before returning.
- Coverage follows risk: the part you call the biggest risk gets the most evidence. Reviewer pass also asks about input size limits.

## Round 4 — v0.4 (2026-12-06), empty KB
| Question | Variant | Minutes | Cost (main Opus / gatherers Sonnet) | Gatherer tool calls | Notes |
|---|---|---|---|---|---|
| Webhook receiving | baseline (round 2) | 6 | $1.40 | — | |
| | skill v0.2 (round 2) | 21 | $4.20 | — | |
| | skill v0.4 | 25 | **$3.85** ($2.40 / $1.45) | 17, 20 | KB entry 237 lines, 33/33 quotes found; 2 extra 1-call subagents to test shell access |
| PDF redaction | skill v0.3 (round 3) | 31 | $6.41 ($2.62 / $3.75) | 126, 92 | |
| | skill v0.4 | 22 | **$4.23** ($2.84 / $1.38) | 20, 20 | KB entry 191 lines, 29/29 quotes found; all 4 lens files in the run folder |

- The budget held (≤20 calls) and gatherer cost fell by 63% on PDF. `kb.py find` replaced the download + grep loops: 35 `find` calls in the PDF run, 0 Grep.
- The main agent is now most of the cost. On PDF it ran 18 `find` calls itself, probably to fix quotes.
- Gatherers made almost no web searches (1 in total). They picked URLs from memory and from `gh search`, so a new or lesser-known source can be missed. Watch this in the blind review.

### Round 4 — blind reviews (each reviewer checked 8 claims per side at the source)
**Webhook: skill v0.4 vs baseline** (skill = A)
| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| baseline | **4** | 4 | **5** | 3 |
| skill v0.4 | 3 | 4 | 3 | **4** |

The reviewer preferred the baseline. It has DDL with partial indexes, a PR-by-PR order of work, retry numbers, alert thresholds and deploy notes. The skill's evidence was much easier to check (a quote and a pinned link for each claim).
The skill repeated the round-2 design error: `email_outbox unique(order_id, kind)` blocks a second partial refund, even though its own E29 (pretix) keys by refund id. It also inferred too much: "a crashed worker never gets stuck" ignores hung workers.
It missed a sentence on a Stripe page it cited ("in some cases, two separate Event objects are generated"). `find` only shows sentences with the words you ask for.

**PDF: skill v0.3 vs skill v0.4** (v0.3 = A)
| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| v0.3 ($6.41) | **4** | 3.5 | **4** | 3.5 |
| v0.4 ($4.23) | 3.5 | **4** | 3.5 | **4** |

v0.3 won narrowly. v0.4 was 34% cheaper and lost a little coverage: it missed the tldextract network call that v0.3 found. In exchange, v0.4 added a subprocess sandbox, "a check that did not run counts as failed", and no PII in logs.
Both overstated "rasterizing is an effective defense": the same paper measures a width leak that survives it. v0.3 even wrote a test that contradicts its own evidence.

Pattern over rounds 1–4: the skill wins on evidence and correctness. It loses on actionability whenever the baseline gives a fuller design (schema, interfaces, numbers, order of work). Research does not catch design errors.

## Changes → v0.5
- Hand-off is a design sketch: schema or DDL, interfaces, numbers with reasons, order of work, what to monitor. Length is whatever the design needs, usually 1–3 pages, instead of "about one page".
- Design check before hand-off: for each key, constraint, state rule, limit and test, ask three things. Which legitimate case could it block? Which failure must it survive? Does any test contradict the evidence?
- Gatherers run ≥3 web searches and read the 2–3 key official pages in full once before quoting with `find`.
- Entailment check also covers your own conclusions: for the 3–5 load-bearing claims, ask the source whether it limits them.

## Round 5 — v0.5 (2026-12-06), empty KB
| Question | Variant | Minutes | Cost (main / gatherers) | Notes |
|---|---|---|---|---|
| Webhook receiving | skill v0.5 | 22 | $4.13 ($2.69 / $1.31) | answer 12.7 KB with DDL, flow, PR order, 12 tests; KB entry 32/32 quotes found; gatherers 21 and 20 calls, 7 web searches; e-mail key is now per business object (`refund_succeeded:re_123`) |

### Blind review (baseline = A, skill v0.5 = B; positions swapped from round 4)
| | coverage | correctness | actionability | concision |
|---|---|---|---|---|
| baseline | 3.5 | 4 | 4 | 3.5 |
| skill v0.5 | **4.5** | **4.5** | **5** | **4** |

This is the first skill win on the webhook question, where v0.2 and v0.4 both lost.
- The reviewer preferred the skill for reversals ("copy the provider's current state"), hung workers (`idle_in_transaction_session_timeout`), poison events, 5 alerts, and a PR order mapped to test ids. Every evidence quote it opened matched.
- The skill's two design errors from earlier rounds are gone. This time the baseline made them: a forward-only state rule that breaks on won disputes and failed refunds, and over-claimed reconciliation.
- Skill weaknesses: it calls the provider API inside the DB transaction, against its own build notes, with no rate-limit plan. One claim cites the wrong evidence block. It dropped Adyen's "use the latest event" condition, the same miss as round 4.
- Missed by both: secret rotation (several signatures), IP allowlist, provider auto-disabling a failing endpoint, storing raw body and headers.
- Cost is still about 3× the baseline. The main agent on Opus is now about two thirds of it.
