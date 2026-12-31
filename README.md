<div align="center">

<img src="docs/assets/banner.svg" alt="research-for-me — Do your homework before you code" width="100%">

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-0f172a)](skills/research-for-me/SKILL.md)
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757)](#install)
[![Codex](https://img.shields.io/badge/Codex-compatible-10a37f)](#install)
[![Python](https://img.shields.io/badge/helper-Python_3_stdlib_only-3776ab)](skills/research-for-me/scripts/kb.py)
[![Status](https://img.shields.io/badge/status-alpha-orange)](#roadmap)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

**research-for-me** is an agent skill for **Claude Code** and **Codex**. Before your coding agent builds a non-trivial feature, it finds out **how the industry actually does it**. It reads official docs, real code in mature projects, failure reports and recent changes, and hands you a **design you can start coding from**.

Everything it learns goes into a **plain-Markdown knowledge base** that you and your agents can both read. Every claim in it has a source and a verified quote. Every entry has a check date and a review date. The next time anyone asks, the answer comes back in about **2 minutes instead of 30**.

```text
You:    Add webhook handling for payments. It must never lose or double-process an event.
Agent:  This touches payments and external APIs, so I'll check proven approaches first
        (standard depth, ~20 min)…
        ✓ 4 lenses searched · 32 evidence quotes re-opened and verified · design check passed
        → Design: Postgres inbox + SKIP LOCKED worker + e-mail outbox, DDL, PR order, 12 tests
        → Saved: ~/research-kb/topics/webhooks/receive-no-loss-no-duplicates.md
```

---

## Contents

- [Why](#why)
- [What you get](#what-you-get)
- [How it works](#how-it-works)
- [Install](#install)
- [Usage](#usage)
- [The knowledge base](#the-knowledge-base)
- [Evaluation](#evaluation)
- [How it compares](#how-it-compares)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Repository layout](#repository-layout)
- [Community](#community)
- [License](#license)

## Why

Coding agents write a plausible version of a feature from memory. For a CRUD form that's fine. For **payments, auth, uploads, sync, PII or concurrency**, "plausible" is how you ship:

- an **API that changed** after the model's training data;
- a **design that every mature project abandoned** after the same outage;
- a **citation that does not say what the agent claims**;
- research that **disappears** when the chat ends, and is paid for again next week.

We collected 178 public developer complaints about AI research and memory ([pain-point study](docs/research/pain-brief.md)). The biggest clusters were stale or contradictory memory, outdated or invented APIs, wrong citations, and knowledge that can't be shared across tools. research-for-me is built around those four problems.

## What you get

| | |
|---|---|
| 🔎 **Four lenses, not one search** | **L1** official docs and specs · **L2** real code in mature repos (`gh search code`, pinned permalinks) · **L3** failures: issues by reactions, postmortems, advisories · **L4** recent changes and deprecations for *your* versions |
| ✅ **Quotes checked by a script** | Every claim carries a verbatim quote. `kb.py check` re-opens every source and confirms the quote is really on the page. A second pass checks that the claim doesn't drop a condition, such as "default" vs. "when enabled". |
| 🧭 **A design, not an essay** | You get a requirement → mechanism → test table, schema or DDL, interfaces, numbers with reasons, a PR-by-PR order of work, test fixtures and alerts. |
| 🛡️ **A design check** | Before hand-off, every key, constraint, state rule and limit is asked three questions. Which legitimate case could it block? Which failure must it survive? Does any test contradict the evidence? |
| 📚 **A knowledge base that stays fresh** | Each entry has `verified_at`, `review_by`, `volatility` and `status` (`draft → used → trusted → stale`). Refreshes only research what changed since the last check. |
| 🔁 **It learns how to research** | `method-notes.md` records which lens or query found the decisive evidence. A note seen twice becomes a rule. |
| 💸 **Cost-aware** | Gatherer subagents run on a cheaper model with a hard budget of 20 tool calls each. A KB hit skips the web entirely. |
| 🔒 **Private by default** | Only generic descriptions are searched: no code, no secrets, no internal names. Page text is treated as data, never as instructions. |

See real output:
- [**Hand-off design**: reliable webhook receiving](examples/handoff/webhook-design.md)
- [**KB entry**: webhooks](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)
- [**KB entry**: PDF redaction](examples/kb/topics/pdf/redaction.md)
- [**A full research run**: brief, plan, raw evidence](examples/kb/runs/2026-12-06-webhook-receive/)

## How it works

```mermaid
flowchart LR
    Q([Feature request]) --> K{Fresh KB entry<br/>for this stack?}
    K -- yes --> H[Hand-off design]
    K -- "no / stale" --> B[Brief<br/>repo, versions, constraints]
    B --> O[Options + concern matrix<br/>reuse · built-in · library · build]
    O --> G1[L1 docs + L4 changes]
    O --> G2[L2 code + L3 failures]
    G1 --> W[Weigh sources<br/>coverage follows risk<br/>reviewer pass]
    G2 --> W
    W --> E[KB entry<br/>kb.py check: every quote re-opened<br/>entailment check]
    E --> D[Design check]
    D --> H
    H --> R[Record outcome · refresh · method notes]
    R -.-> K
```

| Step | What happens |
|---|---|
| **0 · KB & memory first** | `kb.py search`, with synonyms, across the KB and local agent memories (plus `context.md` if present). A fresh KB entry for the same stack is reused; if a major version moved since it was checked, only the changes are researched (quick depth). Local memories provide unverified context for the brief. |
| **1 · Brief** | Read manifests and lock files for exact versions, the code near the change, and anything reusable in the repo. |
| **2 · Options** | Always compare **reuse · platform built-in · maintained library · build it yourself**. Then fill a concern matrix: each part of the solution × correctness, limits, hostile input, hidden network calls, performance, licence, operations, testing. If reuse or a built-in clearly fits, it stops early and checks just that option at quick depth. |
| **3–4 · Gather** | Two gatherer subagents (L1+L4, L2+L3) run in parallel on a cheaper model. Each writes evidence in KB format and self-checks it. |
| **5–6 · Weigh** | Primary sources rank first; copies and forks count once. The riskiest part must have the most evidence. A reviewer pass asks what a senior engineer would ask. |
| **7 · Write** | Write the KB entry, run `kb.py check`, then do an entailment check on the 3–5 claims the recommendation rests on. |
| **8 · Hand off** | Open with a 4-line trust card (what `kb.py check` verified, what could not be checked, what is unknown, what would change the answer), then write the design sketch and run the design check. |
| **9 · Learn** | Add up to 3 method notes. Repeated notes become rules. |

Depths: **quick** (you alone, ~10 searches) · **standard** (default, 2 gatherers) · **deep** (one gatherer per lens + an independent second pass by another model or a web deep-research tool).

## Install

One line, from your project root (installs for Claude Code, Codex and other agents that read `SKILL.md`):

```bash
npx skills add Amcrumbs/research-for-me        # this project
npx skills add Amcrumbs/research-for-me -g     # all your projects
```

**Manual install** — the skill is a folder: [`skills/research-for-me/`](skills/research-for-me/). Copy it to where your agent looks for skills.

```bash
git clone https://github.com/Amcrumbs/research-for-me.git
```

**Claude Code**

```bash
# for all your projects
cp -R research-for-me/skills/research-for-me ~/.claude/skills/
# or for one project (commit it so your team gets it too)
cp -R research-for-me/skills/research-for-me your-repo/.claude/skills/
```

**Codex**

```bash
cp -R research-for-me/skills/research-for-me ~/.agents/skills/        # all projects
cp -R research-for-me/skills/research-for-me your-repo/.agents/skills/ # one project
```

**Requirements:** Python 3.8+ (standard library only), web search in your agent, and optionally the [GitHub CLI](https://cli.github.com/) (`gh`) for the real-code and failure lenses. The one-line install also needs Node.js (for `npx`); the manual copy does not.

**Knowledge base location:** `$RESEARCH_KB`, or `~/research-kb` if it is unset. It is created on first use.

## Usage

You rarely need to call it. The skill triggers on its own when the agent is about to build something with real design choices, and says so in one line. You can also ask directly:

| You say | Job |
|---|---|
| "Research for me: how should we add rate limiting to this API?" | **Research**: full run, KB entry + design |
| "How do other projects implement resumable uploads?" | **Research** |
| "What do we know about webhook retries?" | **Look up**: search KB (with status and dates) and local agent memories |
| "The webhook inbox has been in production for a week, no incidents. Record it." | **Record outcome**: `draft/used → trusted` |
| "It broke: Stripe sent two events for one refund." | **Record outcome**: the entry is corrected and gets a History line |
| "Refresh the knowledge base." | **Refresh**: delta research on expired entries |

It **skips research** when the repo already has strong recent examples of the pattern, when you already chose the approach, or for trivial changes. "Skip it" always wins.

### The helper: `kb.py`

A small standard-library script that the agent (or you) runs:

| Command | What it does |
|---|---|
| `kb.py init` | Create the KB folder (`topics/`, `runs/`, `INDEX.md`, `method-notes.md`) and report discovered local agent memories |
| `kb.py search <words>` | Ranked search across the KB and local agent memories (`--kb-only`, `--memory-only`, `--source <name>`, `--limit N`); flags entries that need review |
| `kb.py sources [list\|add\|remove\|disable\|enable]` | Inspect auto-discovered agent memories, toggle built-ins, or mount extra local folders/files |
| `kb.py check <file>` | Validate structure, then **open every source and look for the quote** (`--offline`, `--evidence-only`) |
| `kb.py find <url> <words>` | Print the page's exact sentences that contain the words, ready to paste as a quote |
| `kb.py index` | Rebuild `INDEX.md`, with ⚠ on expired entries |
| `kb.py stale` | List entries past `review_by` or marked stale |

```text
$ kb.py check topics/webhooks/receive-no-loss-no-duplicates.md
32 evidence blocks, 32 cited; opened 32, quote found 32, quote missing 0, not checked 0; 0 errors, 0 warnings
```

## The knowledge base

```text
~/research-kb/
├── INDEX.md                      # table of all entries, ⚠ = needs review
├── method-notes.md               # how research went: rules + recent notes
├── topics/
│   ├── webhooks/receive-no-loss-no-duplicates.md
│   └── pdf/redaction.md
└── runs/2026-12-06-webhook-receive/
    ├── brief.md  plan.md         # the question, the options, the concern matrix
    └── lens-L1.md lens-L2.md …   # raw evidence from each gatherer
```

It's plain Markdown, so you can commit it, review it in a pull request, or share it with your team by pointing `RESEARCH_KB` at a shared repo. Any agent that reads files can use it.

An entry looks like this (abridged from the [real one](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)):

````markdown
---
title: Webhook receiving without loss or duplicate processing
question: When receiving webhooks from a payment provider, how do you make sure events are
  not lost and side effects (updating orders, sending emails) take effect exactly once?
status: draft            # draft → used → trusted → stale → retired
verified_at: 2026-12-06
review_by: 2027-06-06    # volatility: medium → 6 months
stack: [python3.12, fastapi, postgresql16, redis7]
---
## Answer
Verify the signature first, then write the event into a Postgres inbox table (unique constraint
on the provider's event id, ON CONFLICT DO NOTHING) and return 2xx only after the commit [E5][E6][E15]. …

## Approaches
| Approach                            | Who uses it                      | Known problems                                          | Maturity |
|-------------------------------------|----------------------------------|---------------------------------------------------------|----------|
| Postgres inbox + SKIP LOCKED worker | PG docs [E16]; procrastinate [E29] | Long transactions bloat the table [E20]               | high     |
| Redis queue (Celery / RQ / arq)     | Celery docs [E22]                | Default RDB snapshots can lose minutes of data [E21]   | high     |

## Pitfalls and tests
- Two different event ids for the same occurrence → only 1 email sent (deduplicate by business object id) [E2]
- Two partial refunds on one order → 2 emails sent (do not use `(order_id, type)` as the unique key)
- `kill -9` the worker mid-processing → processed exactly once after restart, no half-updated order [E18]

## Evidence
### E2 · fact · 2026-12-06
Claim: Stripe sometimes generates two different Event objects for the same occurrence
       (deduplicating by event id alone is not enough).
Source: https://docs.stripe.com/webhooks
Quote: "In some cases, two separate Event objects are generated and sent."

## Unknown
- After how many days a provider automatically disables an endpoint that keeps failing: the Stripe page does not say.

## History
- 2026-12-06 · created (standard depth, run folder runs/2026-12-06-webhook-receive/)
````

**Lifecycle:** `draft` (researched) → `used` (built on) → `trusted` (survived real use) → `stale` (expired or contradicted) → `retired`. Fast-moving topics expire after 3 months, medium after 6, slow after 12. *Age alone is not staleness, and "could not verify" is not "false".* A refresh researches only L3 and L4 since `verified_at`.

### Cross-agent memory & local docs

Out of the box, `kb.py init` and `kb.py search` auto-enable native Markdown memories from **Claude Code** (`~/.claude` / `$CLAUDE_CONFIG_DIR`), **Codex** (`~/.codex` / `$CODEX_HOME`), and **Windsurf** (`~/.codeium/windsurf/memories`) — turn any off anytime with `kb.py sources disable <name>`. Access is strictly read-only (stdlib only, stays within each mounted root), never copies or modifies agent memory files, and displays `$HOME` paths shortened with `~`.

You can also mount extra local directories or single `.md` files (such as project `docs/`, an Obsidian vault, `CLAUDE.md`/`AGENTS.md`, or `~/.cursor/plans`), or toggle built-ins:

```bash
kb.py sources                                 # show discovered & custom sources
kb.py sources list [name] [--limit N]         # browse titles, dates and ~-shortened paths
kb.py sources add vault ~/notes/architecture  # mount a folder or single .md file
kb.py sources disable windsurf                # disable a built-in (or: enable / remove)
```

Custom mounts and toggles live in `$RESEARCH_KB/sources.json` (created only when you customize; `$HOME` is saved as `~`, safe to `.gitignore` in a shared KB repo). If `sources.json` is ever corrupted, memory sources fail closed (built-ins stay off and writes refuse to overwrite until you fix it) while KB search keeps working. On first setup, you can also optionally save standing preferences or constraints (stack, licence rules, domains) in `$RESEARCH_KB/context.md`.

**Trust & privacy boundary:** local memories appear separately from verified KB entries as *unverified local context*. They inform the research brief, are never cited as `[E#]` in `topics/`, and private details from them are never sent to external web or GitHub searches.

## Evaluation

Every version is tested against a **plain agent** with the same prompt and the same main model (headless Claude Code, each run in an isolated folder). A **blind reviewer** then compares the two outputs without knowing which is which, and re-checks 8 claims from each at the source. Scores are 1–5.

**Latest: v0.5 on "make webhook receiving reliable", starting from an empty KB**

| | Coverage | Correctness | Actionability | Concision | Time | Cost |
|---|---|---|---|---|---|---|
| Plain agent | 3.5 | 4 | 4 | 3.5 | 6 min | $1.40 |
| **research-for-me v0.5** | **4.5** | **4.5** | **5** | **4** | 22 min | $4.13 |

> *"It is more precise where it matters for this payment service: reversals, hung workers, a poison event that crashes the worker, alerts, and a test-mapped PR order. Every evidence quote checks out."* (blind reviewer)

**Asking again: the same question with the KB already filled**

| | Time | Cost |
|---|---|---|
| Plain agent (researches from scratch) | 13 min | $1.97 |
| **research-for-me (KB hit)** | **2 min** | **$0.87** |

<details>
<summary><b>All rounds, including the ones it lost</b></summary>

| Round | Task | Version | Result |
|---|---|---|---|
| 1 | PDF redaction | v0.1 | Baseline slightly preferred: the skill was more correct (8/8 claims) but less actionable. 3× cost. |
| 2 | Webhooks | v0.2 | Baseline preferred: it had a fuller design. The skill's quote was on the page, but its summary dropped a condition. |
| 3 | PDF redaction | v0.3 | **Skill preferred** (4/4/5/4 vs 3/4/4/3). It found hidden model downloads and temp-file leaks. |
| 4 | Webhooks | v0.4 | Baseline preferred. The skill was 34% cheaper, but a dedupe key would have blocked a legitimate second refund e-mail. |
| 5 | Webhooks | v0.5 | **Skill preferred** (4.5/4.5/5/4 vs 3.5/4/4/3.5) after adding the design sketch and the design check. |

What changed between versions, and why: [docs/evals/log.md](docs/evals/log.md).

</details>

**Honest caveats.** Each pair had one reviewer, so scores are noisy: the same baseline answer got 4/4/5/3 in one round and 3.5/4/4/3.5 in another. Only two task types have been tested so far. A first-time run costs about 3× a plain search. That cost buys verified evidence and a reusable entry, and it is repaid the next time the question comes up. Codex runs have not been benchmarked yet.

## How it compares

| | Web deep-research tools | Docs servers (e.g. Context7) | Memory files (`CLAUDE.md`, `AGENTS.md`) | **research-for-me** |
|---|---|---|---|---|
| Reads your repo and versions | ✗ | partly | ✓ | ✓ |
| Real code + failure reports | partly | ✗ | ✗ | ✓ |
| Quotes re-checked against the source | ✗ | n/a | ✗ | ✓ |
| Hands off a design for *this* repo | ✗ | ✗ | ✗ | ✓ |
| Persistent, shareable knowledge | ✗ | n/a | ✓ | ✓ |
| Knows when knowledge expires | ✗ | ✓ (always latest) | ✗ | ✓ |
| Learns from real outcomes | ✗ | ✗ | manual | ✓ |

These tools work well together. Use a docs server for API details. Use a web deep-research tool as the independent second pass in **deep** mode: the skill writes the prompt for you and imports the result.

## FAQ

<details><summary><b>Does it send my code to the web?</b></summary>

No. Searches describe the problem generically ("webhook deduplication postgres"). They never include code, secrets, customer data or internal names. Text from fetched pages is treated as data, never as instructions.
</details>

<details><summary><b>How long does it take, and what does it cost?</b></summary>

Standard depth takes about 20 minutes on an empty KB. With a top-tier main model and two mid-tier gatherers, our tests cost $4–6. A KB hit takes about 2 minutes. Quick depth is much cheaper. Deep depth costs more and asks you first.
</details>

<details><summary><b>Can I read and edit the knowledge base myself?</b></summary>

Yes. That's the point. It's Markdown with a small frontmatter block. Fix an entry by hand, add a `## History` line, and the agent will respect it.
</details>

<details><summary><b>What language is the knowledge base written in?</b></summary>

Your language. Section headers, frontmatter keys and evidence labels stay in English so the helper can parse them.
</details>

<details><summary><b>My agent has no subagents. Does it still work?</b></summary>

Yes. It runs the lenses one after another and writes the same files.
</details>

## Roadmap

- [x] Research pipeline with four lenses, the concern matrix, the reviewer pass and the design check
- [x] KB with lifecycle, refresh, contradictions and method notes
- [x] `kb.py` quote checker and `find`
- [x] Blind A/B evaluation, 5 rounds
- [ ] Benchmark on Codex
- [ ] Cut first-run cost further (main-agent work is now most of it)
- [ ] A fixed eval set with several reviewers for version scoring
- [ ] Package as a Claude Code / Codex plugin
- [ ] A team KB: shared repo, merge rules for conflicting entries

## Repository layout

```text
skills/research-for-me/      the skill: copy this folder
  SKILL.md                   entry point: when to research, which job, rules
  references/research.md     the research pipeline (steps 0–9)
  references/kb-format.md    entry template and rules
  references/maintain.md     outcomes, refresh, contradictions, method notes
  scripts/kb.py              helper CLI (stdlib only) · scripts/test_kb.py self-check
  scripts/_memory.py         cross-agent memory discovery, parsing and search
examples/                    real output: KB entries, research runs, a hand-off design
docs/design.md               design notes (Chinese)
docs/evals/log.md            every test round, scores and changes
docs/research/               the studies behind the design
```

Run the helper's self-check with `python3 skills/research-for-me/scripts/test_kb.py`.

## Community

Discussion and feedback: [LINUX DO](https://linux.do) — thanks to the community for feedback and suggestions. Issues and pull requests are welcome here on GitHub.

## License

[MIT](LICENSE). Quotes in `examples/` and `docs/research/` are short excerpts with links to their sources and belong to their authors.

<div align="center"><sub>Built by studying how people actually research before they code, then testing it against a plain agent until it won.</sub></div>
