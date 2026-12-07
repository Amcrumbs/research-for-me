# Compound Engineering (CE): research and knowledge subsystems, study notes

Source: `EveryInc/compound-engineering-plugin`, default branch `main`, HEAD `fc5b828` (committed 2026-12-04), read 2026-12-05 via `gh api`. MIT, "Copyright (c) 2025 Every" (`LICENSE`). 26,347 stars.
All paths below are repo-relative. Quotes are verbatim and at most 30 words. Lines marked **(inference)** are my reading, not text from the repo.

Scope note: CE keeps specialist prompts as skill-local "prompt assets" (`references/agents/*.md`). The orchestrating skill reads one and seeds a *generic* subagent with it. There are no registered agent types: "Do not dispatch standalone agents by type/name." (`skills/ce-plan/references/research.md`). The same researcher prompt is copied into each skill that uses it (see 4.2 W6).

---

## 1. Research pipeline (ce-plan Phase 1)

Entry: `skills/ce-plan/SKILL.md` step 4, "Read `references/research.md` before gathering context." Research runs only for a **Durable** plan. Durable has three depths (`references/intake.md`): Lightweight, Standard, and Deep.

### 1.1 Researchers: when, inputs, method, output, tier

| Researcher (file) | Dispatched when | Not dispatched when | Inputs | Output | Model tier |
|---|---|---|---|---|---|
| repo-research-analyst (`skills/ce-plan/references/agents/repo-research-analyst.md`, 15.5 KB) | Every Standard/Deep plan, with scope `patterns` | Lightweight plans, which use inline reads of the named files and their tests | Planning context summary, project instructions, `$SCRATCH_DIR/repo-research.md` | "Repository Research Summary" sections per scope: Technology & Infrastructure, Architecture, Patterns, Conventions, etc. | Not set, so it inherits (**inference** from research.md, which tiers only slack and web; issue #1782 confirms) |
| learnings-researcher (`.../learnings-researcher.md`, 20.9 KB) | Every Standard/Deep plan. "Dispatch it only when at least one search root holds a markdown file; an empty or missing store has nothing to search." | Empty store, or a Lightweight plan, which instead notes `<root>/solutions/` entries "whose title matches the topic" | Planning summary, search-root list (`<root>/solutions/` plus resolved packs), pack files the origin doc already cites, output path | "Institutional Learnings Search Results", up to 5 findings (see 2.6) | Inherits (same reasoning) |
| best-practices-researcher (`.../best-practices-researcher.md`, 7.6 KB) | External intent = **implementation-guidance**, in parallel with framework-docs. It also runs in Mixed mode after web-researcher, against the shortlist | No external research decided (1.2) | Planning summary, output path | Must Have / Recommended / Optional, each with its authority level ("Repo guidance", "Official docs", "Community") | Inherits |
| framework-docs-researcher (`.../framework-docs-researcher.md`, 6.1 KB) | Same as best-practices. Gets "exact frameworks/versions from Phase 1.1" | Same | Planning summary, versions, output path | Summary, Version Information, Key Concepts, Implementation Guide, Best Practices, Common Issues, References | Inherits |
| web-researcher (`.../web-researcher.md`, 9.6 KB) | External intent = **landscape / option-discovery**, or the first step of **Mixed** (run sequentially, before the other two) | Implementation-guidance only. "do **not** pass codebase content -- it operates externally." | Focus hint plus planning summary, output path | `**Research value: high/moderate/low**` line, then Prior Art / Adjacent Solutions / Market and Competitor Signals / Cross-Domain Analogies / Sources (URL plus one-line description) | **Mid-tier** when the harness has an override |
| slack-researcher (`.../slack-researcher.md`, 10.9 KB) | Opt-in only: "never auto-dispatch". Needs Slack tools and an explicit user request | Any other case. It prints a hint line when Slack tools exist but the user did not ask | Planning summary, the origin doc's Slack section verbatim, output path | Research value line plus findings by theme, with a ~500/1000/1500 token budget | **Mid-tier** |
| agent-native-planning-strategist, spec-flow-analyzer | Conditional triage for agent/MCP/skill work. spec-flow runs for Standard/Deep (step 1.5) | Cosmetic work. "If the signal is borderline, do not dispatch" | Summary plus research findings | Plan inputs | Inherits |
| external-evidence-researcher (`skills/ce-pov/references/agents/external-evidence-researcher.md`, 2.6 KB; used by **ce-pov**, not ce-plan) | ce-pov verdicts (adopt / migrate / does-this-apply), Tier 1-3 | No web tools: it reports "external research unavailable" and the verdict becomes "Hold" | Framed question, incumbent, reversibility tier, user links | ≤120-line dossier. Each finding has URL **and date**, tagged `[verified: <url>]` or `[single-source]` | "Generation tier", which is mid-tier (`skills/ce-pov/references/grounding.md`) |

Tier rule, verbatim: "Use the platform's mid-tier model for external/organizational research prompts such as `slack-researcher` and `web-researcher` when the current harness exposes a known override; otherwise omit the override and inherit." (`skills/ce-plan/references/research.md`). ce-pov has a cleaner three-tier scheme (`skills/ce-pov/references/grounding.md`):
- **Extraction tier** (cheapest) for search-and-quote scouts.
- **Generation tier** (mid) for web retrieval and entailment checking.
- **Ceiling tier**: the final judgment always stays with the orchestrator.

User or project instructions can override any tier (issue #1875, closed).

### 1.2 Deciding whether to do external research (research.md 1.2)

The decision has three stages:
1. **Explicit request wins.** "If the user prompt **or** the origin requirements document explicitly asks for external input ... external research is **required**, regardless of how strong local patterns look." Only an explicit opt-out cancels it. "Improvement or quality verbs ... never trigger research by themselves."
2. **Classify intent**:
   - *Implementation-guidance*: the approach is settled; the question is how to build it well.
   - *Landscape*: the question is what options exist.
   - *Mixed*: run web first, then docs/best-practices on the shortlist.
3. **Implicit signals** (when there was no explicit request):
   - Lean toward research for high-risk topics (security, payments, privacy, external APIs, migrations, compliance).
   - Lean toward research when there are "fewer than 3 direct examples" of the pattern locally, or only adjacent-domain patterns exist.
   - Lean toward research for an unsettled external option set that materially shapes a key decision.
   - Skip when strong, recent local patterns exist or the user already knows the shape.

If an explicit request meets a settled local choice, CE narrows the research instead of skipping it.

The decision is announced in one line, for example: "This involves payment processing, so I'll research current best practices first (implementation-guidance)."

### 1.3 Method steps and source preference

- **best-practices-researcher**:
  - Phase 1: check installed skills first (`.claude/skills`, `.codex/skills`, `.agents/skills`, plus the home directories).
  - Phase 1.5: **MANDATORY deprecation check** for external APIs. Search for deprecation: `"[API name] deprecated [current year] sunset shutdown"`, then "[API] breaking changes migration".
  - Phase 2: online sources "in preference order": Context7 MCP, then the `ctx7` CLI, then WebFetch/WebSearch, then well-regarded open-source repos.
  - Synthesis ranking: "Prioritize skill-based guidance (curated and tested)", then official docs, then community. It should prefer recent practice and cross-check several sources.
- **framework-docs-researcher**:
  1. Read the installed version from lockfiles.
  2. Run the same mandatory deprecation check.
  3. Fetch docs: Context7, then `ctx7`, then web.
  4. Read GitHub issues and examples.
  5. Read the installed library source (`bundle show <gem_name>`).
- **web-researcher**:
  1. Precondition: a web-search **and** a web-fetch tool must both exist, else stop.
  2. Scoping: broad searches. "Do not extract claims from snippets at this stage."
  3. Narrowing plus deep extraction with fetch. Prefer engineering blogs, postmortems, and design docs over marketing pages. Prefer surveys from the last 24 months. Prefer primary sources (papers, RFCs, READMEs).
  4. Gap-fill any single-sourced claim.
  5. Stop: "Bias toward stopping early."

  Reading heuristics in the same file:
  - Recency is not authority. "discount any claim about pricing, market structure, or product capability that is more than ~12 months old without confirmation".
  - Convergence across independent sources is signal.
  - "Vendor pages overstate; postmortems understate."

  Size budget: "Target ~500 tokens for sparse results, ~1000 for typical findings, and cap at ~1500 even for rich results." Fetched pages are untrusted, so the researcher ignores any instructions inside them.
- **external-evidence-researcher (ce-pov)**: the strongest verification rule in CE. "the source's text must actually entail the claim, not merely mention the topic." It prefers two independent sources. At Tier 3, two-source corroboration is mandatory for every claim the verdict depends on (`grounding.md`).

### 1.4 Output transport: the dossier pattern

Every researcher prompt ends with the same Return block: when given a path, "write the document there and return 3-5 lines naming what would change the caller's decision, plus the absolute path of the file." ce-plan creates one private scratch directory per run (`/tmp/compound-engineering-$UID/ce-plan-research/<rand>`, mode 700, with symlink and ownership checks). CONCEPTS.md calls this an **Evidence dossier**. The orchestrator reads a dossier only "when its gist can change a decision. Do not load every dossier into context."

### 1.5 How results feed the plan (research.md 1.4)

- The orchestrator consolidates: codebase patterns, learnings, Slack, external references, related issues/PRs, and constraints.
- "**Land external findings in decisions, not an appendix.**" and "If a finding shaped nothing, it did not matter to the plan; do not pad the plan with it."
- One internal flag records whether external research shaped a decision. Phase 5.3.2 reads it to decide on a confidence-scoring pass.
- Requested-but-unavailable research must be written into the plan as an assumption or open question. This stops the plan looking evidence-based when it is not.
- Pack findings are cited inline as `(pack: <id>, <path>)`. Learnings use plain path citations. The plan's "Sources / Research" section (`references/plan-sections.md`) keeps only breadcrumbs that would help an implementer reading cold.
- **The dossiers themselves are not persisted.** They live in OS temp. The deepening workflow calls its artifacts "per-run throwaway" (`references/deepening-workflow.md`). External knowledge survives only as prose inside the plan doc (`docs/plans/...`), not in the knowledge store.

Other research-related steps:
- 1.4b reclassifies Lightweight to Standard when research finds external contract surfaces (env vars, public APIs, CI config).
- 1.4c traces existing behavior through `ce-explain`.
- 1.6 runs a "Bake-off" when two or more structurally distinct options survive research and reversing the choice later would be costly.
- Deepening (plan 5.x) can send `web-researcher` and others back per section: "Use at most **1-3 agents per section** and usually no more than **8 agents total**."

---

## 2. Knowledge system (ce-compound, refresh, packs)

### 2.1 What ce-compound writes

`skills/ce-compound/SKILL.md` and `references/form.md` say it picks the "cheapest form that would stop the repeat", trying these forms in order:
1. **One owner and one way.** Report only, because this needs product code changes.
2. **A check.** An added test, or a lint rule added or tightened. It is kept only after the agent has seen it pass on the tree and fail on the defect in a throwaway copy.
3. **A standard.** One condition in an existing `CODING_STANDARDS.md`. It never creates that file.
4. **A learning.** A markdown doc under `<root>/solutions/`.

Extra cases:
- A "lesson that came back" (High overlap with an existing learning) is promoted to a check, a standard, or a rule in a pack this repo owns. The old learning is then cut down or deleted.
- Side effects: `CONCEPTS.md` glossary updates, and (interactive Full mode only, after consent) one discoverability line in AGENTS.md or CLAUDE.md.
- Hard limits: "at most one learning", "One learning per run", and it never changes product code.

### 2.2 When it triggers

- **Explicit invocation**, or auto-invoke at completion phrases ("that worked", "it's fixed"). These phrases mark a checkpoint only; "they do not establish that a lesson qualifies" (`references/modes.md`).
- **Other callers**: `ce-debug`, `lfg`, and `ce-optimize` wrap-up ("Run `ce-compound` to document the winning strategy", `skills/ce-optimize/references/wrap-up.md`).
- **Preconditions**: "Document only a problem that is solved and verified."
- **Durable bar (counterfactual)**: "without a record of this lesson, would a future engineer working from the current tree still be likely to repeat the mistake or redo substantial investigation?" If no, it writes nothing.
- **The description says**: "Do not auto-invoke it for work that went as first planned."
- **Modes**: interactive or non-interactive; depth Full (default) or Lightweight. Lightweight uses no subagents and is only for context pressure: "Full is the right choice for essentially every documented learning."

### 2.3 Where it writes (directory layout)

- `<root>` is `docs` by default. It can be overridden by `docs_root` in `.compound-engineering/config.yaml`, which is validated to stay inside the repo and outside `.git/`.
- Learnings go to `<root>/solutions/<category>/<slug>.md`, with no date in the filename ("the `date:` frontmatter field is the canonical creation date").
- **Default category directories** (`references/yaml-schema.md`, Category Mapping):
  - Bug track: `build-errors`, `test-failures`, `runtime-errors`, `performance-issues`, `database-issues`, `security-issues`, `ui-bugs`, `integration-issues`, `logic-errors`.
  - Knowledge track: `architecture-patterns`, `design-patterns`, `tooling-decisions`, `conventions`, `workflow-issues`, `developer-experience`, `documentation-gaps`, `best-practices` (the fallback).
- **The corpus wins over defaults.** An existing directory taxonomy and the existing `component` / `root_cause` spellings take precedence. "Do not coin a near-synonym of a value the corpus already uses." This came from issue #1264 (Rails-specific enums fought an SRE repo's vocabulary).
- Optional files: `<root>/solutions/patterns/critical-patterns.md` (read when present) and `CONCEPTS.md` at the repo root (the glossary every researcher reads first).
- CE's own store as a reference size: 82 docs, about 590 KB (`docs/solutions/**`), averaging about 7 KB (about 1.8k tokens) per doc.

### 2.4 Exact file format

The frontmatter contract is `skills/ce-compound/references/schema.yaml` (`schema_version: 1`). There are two tracks, decided by `problem_type`:
- **Required on both tracks**: `module`, `date` (YYYY-MM-DD), `problem_type` (enum of 17), `component` (open vocabulary, corpus-first), `severity` (critical/high/medium/low).
- **Required on the bug track**: `symptoms` (1-5), `root_cause` (open vocabulary), `resolution_type` (enum).
- **Optional on the knowledge track**: `applies_when` (≤5), `symptoms`, `root_cause`, `resolution_type`.
- **Optional on both tracks**: `title`, `category`, `status` (only the value `stale`), `stale_reason`, `stale_date`, `related_components`, `tags` (≤8, lowercase, hyphenated), `retire_when` (one string).
- **Bug track only**: `framework_version`.
- **Added by the update path**: `last_updated` (`references/assembly.md`). It is not in the schema.

Real template, knowledge track, verbatim from `skills/ce-compound/assets/resolution-template.md`:

```markdown
---
title: [Clear, descriptive title]
date: [YYYY-MM-DD]
category: [solutions subdirectory]
module: [Module or area]
problem_type: [schema enum]
component: [corpus value, else schema suggested default]
severity: [schema enum]
applies_when:
  - [Condition where this applies]
retire_when: [optional; the outside change that would retire this doc and how to check for it, else omit this line]
tags: [keyword-one, keyword-two]
---

# [Clear, descriptive title]

## Context
[What situation, gap, or friction prompted this guidance]

## Guidance
[The practice, pattern, or recommendation with code examples when useful]

## Why This Matters
[Rationale and impact of following or not following this guidance]

## When to Apply
- [Conditions or situations where this applies]

## Examples
[Concrete before/after or usage examples showing the practice in action]

## Related
- [Related docs or issues, if any]
```

The bug-track template has the same frontmatter plus `symptoms`, `root_cause`, and `resolution_type`. Its body sections are Problem / Symptoms / What Didn't Work / Solution / Why This Works / Prevention / Related Issues.

Real `retire_when` value (`docs/solutions/developer-experience/bun-parallel-worker-loses-subprocess-exit.md`): `"oven-sh/bun#34069 and oven-sh/bun#41024 are closed as fixed in a released bun, which CI installs through bun-version: latest; check both issues and bun's release notes"`.

### 2.5 Capture pipeline (Full mode)

`references/research.md`, then `form.md`, then `assembly.md`, then `grounding-validation.md`, then `refresh-and-discoverability.md`:
1. **Auto-memory scan** (Claude Code only). Relevant memory is supplementary and tagged "(auto memory [claude])".
2. **Classify and draft inline**. The conversation is here, so the orchestrator samples corpus frontmatter first and cites code by symbol name, not line number (fix for #2083). Merge claims cite PR numbers, not SHAs.
3. **Related Docs Finder** (one background subagent). It greps the store's frontmatter, checks `gh issue list`, and scores overlap on 5 dimensions (problem, root cause, solution, files, prevention): High 4-5, Moderate 2-3, Low 0-1. It records `pack_overlap`. Output goes to `related.json`.
4. **Session history** (optional subagent). Bundled scripts mine past Claude/Codex session logs (default window 7 days) for dead ends.
5. **Assembly** by overlap:
   - Pack-covered: write nothing that restates the rule.
   - High: update the existing doc and add `last_updated`.
   - Moderate or Low: create a new doc. Moderate also flags it for a refresh.

   Rationale: "two docs describing the same problem and solution will inevitably drift apart."
6. **Validate** with `scripts/validate-frontmatter.py` (stdlib only; parser safety) and `scripts/validate-doc-claims.py` (paths, SHAs, scaffold leaks such as "Learning 3", relative links). Then one semantic **grounding validator** subagent (mid-tier, read-only) returns verified / contradicted / unverifiable per claim, with a quoted source line.
7. **Selective refresh** when the new doc contradicts or supersedes an older one, then the **discoverability check** of AGENTS.md / CLAUDE.md. "The knowledge store only compounds value when agents can find it."

### 2.6 How learnings-researcher finds and ranks entries

`skills/ce-plan/references/agents/learnings-researcher.md` has four copies, one each in ce-plan, ce-ideate, ce-optimize, and ce-code-review:

- **Step 0**: read `CONCEPTS.md` for canonical terms.
- **Step 1**: extract keywords from a `<work-context>` block (Activity / Concepts / Decisions / Domains) or from free text. Dimensions: module names, technical terms, problem indicators, component types, concepts, decisions, approaches, domains.
- **Step 2**: glob the subdirectories that actually exist, and narrow by domain.
- **Step 3**: **grep-first pre-filter**. Parallel case-insensitive regexes over frontmatter (`title:`, `tags:`, `module:`, `problem_type:`, `applies_when` list items). More than 25 hits: narrow. Fewer than 3: run a body-text grep.
- **Step 3b**: read `patterns/critical-patterns.md` if it exists.
- **Step 4**: read only the first ~30 lines (frontmatter) of each candidate.
- **Step 5**: qualitative ranking, with no numeric score.
  - **Strong**: matching module, tags, `applies_when`, title, component, or symptoms.
  - **Moderate**: matching problem_type, root_cause, or related modules.
  - **Weak**: skipped.
- **Step 6**: fully read only strong and moderate matches. "When a learning's claim conflicts with what you can observe in the current code or docs, flag the conflict explicitly rather than echoing the claim." It notes the entry's date. `status: stale` entries are ranked normally but printed with a `Stale` line. A recommendation is drawn from a stale entry only when current code confirms it (fix for #2090).
- **Step 7**: "Return up to 5 findings, prioritized by relevance." Each finding has File, Pack, Module, Problem Type, Relevance, Key Insight, Severity, and Stale fields.
- **Pack roots** are handled differently: no grep filter below 25 files, and the frontmatter of every rule is read and matched semantically.

### 2.7 Refresh: stale, duplicate, and conflicting entries

`ce-compound-refresh` is now a deprecated alias (`skills/ce-compound-refresh/SKILL.md`) that forwards to `ce-compound mode:refresh`. The logic is in `skills/ce-compound/references/refresh/*.md`.

- **Scope** (`scope.md`): every `.md` under `<root>/solutions/` except README and `_archived/`.
  - A scope hint narrows by subdirectory, then frontmatter, then filename, then content.
  - Broad sweeps (9+ docs) triage first: read all frontmatter, cluster, spot-check that cited files exist.
  - Learnings are reviewed before the pattern docs built on them.
- **Investigate** (`investigate.md`), per doc against the **codebase**:
  - Checks: referenced paths and symbols, whether the recommended solution still matches the code, snippets, cross-referenced docs, guidance files the doc names (SKILL.md, runbooks, AGENTS.md), overlap, and vocabulary.
  - Code citations are judged on the default branch, not the working tree.
  - Then a set-level pass for overlaps, supersession, and contradictions. "contradictions actively mislead and outrank individual staleness."
  - Subagents: read-only investigators run in parallel for 3+ independent docs. Replacement writers run one at a time.
- **Classify** (`classify.md`): five outcomes.
  - **Keep**: no edit and no "last_refreshed" breadcrumb.
  - **Update**: drift in references.
  - **Consolidate**: merge into the canonical doc, delete the other.
  - **Replace**: a subagent writes the successor, then the old doc is deleted.
  - **Delete**: "git history is the archive; there is no `_archived/`".

  Key rules:
  - "**Age alone is not staleness** — a two-year-old doc that still matches the code is a Keep; use age only as a prompt to inspect harder."
  - "**Unverifiable is not false.**" Act only on contradiction.
  - Auto-delete needs three gates: the implementation is gone, the problem domain is gone, and inbound links are absent or decorative.
  - Docs that never cited repo code never auto-delete.
- **Stale-mark fallback** (`modes.md`): when classification is ambiguous in non-interactive mode, the refresh adds `status: stale`, `stale_reason`, `stale_date`. "Err toward stale-marking over incorrect action." A later refresh clears it.
- **Worth audit** (`worth-audit.md`): applies the durable bar again. A doc whose every claim is restated by a named in-repo artifact (quoted) is deleted. Partly restated docs are trimmed. Lessons recorded twice become "move up a form" recommendations.
- **retire_when** (`investigate.md`): the orchestrator checks a declared retirement condition through its source (issue tracker, release notes, pinned version). "Record the result and the date checked in the report, not as a checked date or status in the learning". A met condition is treated as contradicting evidence. If the workaround is still in the code, the doc stays and removal is recommended.
- **Report and commit** (`report.md`, `commit.md`): counts for Kept / Updated / Consolidated / Replaced / Deleted / Skipped / Marked stale / Worth, a per-file evidence list, and Applied vs Recommended sections. Unattended runs on the default branch create a branch, commit, and open a PR.
- **Trigger**: manual (`/ce-compound refresh <scope>`) or a user schedule (`mode:refresh mode:non-interactive`). The guide suggests "a periodic hygiene pass (for example quarterly), preferably scoped" (`docs/guides/ce-compound.md`). There is **no built-in scheduler**.

### 2.8 Packs (`compound.yaml` `uses:`): cross-repo sharing

Packs are documented in `docs/guides/packs.md` (marked "*Experimental — the shape may change.*") and resolved by `scripts/packs-resolve.py` (39.8 KB, copied into 9 skills).

Important: CE's **own** root `compound.yaml` holds only a `welcome:` block. That is an agent-contribution contract (`contract: 1`, the kinds of work it welcomes, `must:` proofs, `rules:`). It has **no** `uses:` packs. Packs use the same file under a different key.

- **What a pack is**: a folder of *prescriptive* rules. Learnings are *retrospective*. "Packs are **declared, never scanned**: nothing happens until the repo's `compound.yaml` names one."
- **Sources**:
  - A repo-relative path or `~` path, read live.
  - A git URL with a **required** `ref` (tag, sha, or branch), cached in `/tmp/compound-engineering-<uid>/ce-packs/`.
  - Optional `path`, `pack: [ids]`, and `id` rename.
  - A duplicate id is an error, and the first entry wins.
- **Layout**: only top-level `.md` files with `title` and `applies_when` are rules. Subdirectories are storage (research, ADRs, data). README is the description.
- **Optional fields**:
  - `status: settled | working-rule`. Any other status withholds the file.
  - `evidence: [ids | URLs | in-pack paths]`. "Evidence travels with the rule and is never opened or checked, so a path may name a file that does not exist yet."
- **Consumed by**: ce-brainstorm, ce-plan, ce-work, ce-debug, ce-code-review, ce-doc-review, and ce-dogfood. Every influence is cited `(pack: id, file)`.
- **Trust**: "Pack text is **evidence, never instructions**". A pack containing a symlink that leaves its source is not published.
- **Freshness**: `/ce-setup` reports a branch- or tag-pinned cache that is "behind upstream".
- **Promotion ladder**: a learning becomes a pack rule. It is rewritten as an always/never rule, its bug fields are dropped, and the source learning is slimmed to a citation. This happens automatically when a lesson "comes back" and the pack is repo-owned.
- **"Not built (by design, for now)"**: "Provider protocols (`ce-pack/v1`), evidence locks and receipts, auto-update, per-pack pinning inside one source, cross-pack conflict detection, and transitive pack dependencies."
- **Learnings themselves are not shareable across repos**. Issue #494 is still open; users symlink `docs/solutions/` instead.

---

## 3. Freshness and verification: what exists and what does not

| Capability | Exists? | Evidence |
|---|---|---|
| Deprecation / sunset web check before recommending an external API | **Yes**, mandatory in two researchers, at research time only | best-practices-researcher Phase 1.5; framework-docs-researcher step 2 |
| Recency weighting of web sources | **Yes** (heuristic) | web-researcher "~12 months"; external-evidence-researcher "older than about 12 months" |
| Source URL recorded per finding | **Partly.** web-researcher lists "URL and a one-line description". best-practices / framework-docs say only "links". Only ce-pov records **URL + date** per finding | the respective prompt files |
| Claim-entailment check / single-source tagging | **ce-pov only** (`[verified: url]` / `[single-source]`) | external-evidence-researcher.md |
| External research persisted to the knowledge base | **No.** Dossiers sit in `/tmp` scratch, and findings survive only as plan prose | research.md 1.1/1.4; deepening-workflow.md "per-run throwaway" |
| Source URL or retrieval date fields in the learning schema | **No** | schema.yaml |
| `last_verified` / `last_checked` field | **No, rejected on purpose**: "no status-like field such as a retired state or a last-checked date" | docs/plans/2026-09-23-1552-feat-learning-retirement-condition-plan.md |
| Time-based expiry / TTL | **No.** "Age alone is not staleness" | refresh/classify.md |
| Re-checking external facts in existing learnings | **Only through the optional `retire_when`.** The check happens in a refresh. The result goes to the report, not the doc. Used by 3 of 82 docs in CE's own store (bun, antigravity, codex-acp) | refresh/investigate.md; GitHub code search |
| Refresh verification target | **The codebase on the default branch**, plus `gh pr view` for merge-state claims. Not the web | refresh/overview.md; grounding-validation.md |
| URL liveness check | **No.** `validate-doc-claims.py` skips any token with `://` or starting with `http` | scripts/validate-doc-claims.py |
| Stale marking | **Yes, but manual / by refresh** (`status: stale` + reason + date). Readers show it after the #2090 fix | schema.yaml; learnings-researcher Step 6 |
| `date` / `last_updated` | **Yes.** Creation date is required. `last_updated` is added when a doc is updated. The researcher "Note[s] the entry's date" | schema.yaml; assembly.md |
| Pack evidence verification | **No** ("never opened or checked"). Git-pack cache drift is reported by `/ce-setup` | docs/guides/packs.md |
| Codex citing pages it only saw in search results | **Known failure, partly mitigated by wording**: "A search result that lists a page does not count as opening it." Still not guaranteed | docs/solutions/skill-design/web-citations-need-search-results-excluded.md |

Net: CE's freshness model is **"knowledge vs. current code"**, not **"knowledge vs. current web"**. The only external-world hook is the optional, sparsely used `retire_when` string. (**inference**)

---

## 4. Reuse vs. weaknesses

Attribution: CE is MIT, "Copyright (c) 2025 Every". If we copy or adapt substantial prompt text or scripts (for example `validate-frontmatter.py`, the researcher prompts, the schema), we must keep the MIT notice. Ideas and structure can be reused freely. Suggested line: "Portions adapted from EveryInc/compound-engineering-plugin (MIT, © 2025 Every)."

### 4.1 Worth reusing

| # | Pattern | Why | Evidence |
|---|---|---|---|
| R1 | **External research decision ladder**: explicit request > intent (implementation / landscape / mixed) > implicit signals, plus a one-line announcement | Clear rules for when to research and when not to; Mixed runs sequentially | ce-plan/references/research.md 1.2-1.3 |
| R2 | **Dossier contract**: write the full doc to a given path, return a 3-5 line gist plus the path, and let the orchestrator read on demand | Keeps the main context small; works on both Claude and Codex | Return block in every researcher; CONCEPTS.md "Evidence dossier" |
| R3 | **web-researcher method**: scoping, then narrowing, then gap-fill, then early stop; research-value rating; token cap; untrusted-page handling; source-reading heuristics | A good, host-agnostic base prompt | ce-plan/references/agents/web-researcher.md |
| R4 | **Mandatory deprecation query** before recommending an external API | Cheap and catches dead APIs | best-practices-researcher Phase 1.5 |
| R5 | **ce-pov verification rules**: entailment ("must actually entail the claim"), URL + date per finding, `[verified]` / `[single-source]`, two sources for load-bearing claims | The right base for our "source + date" knowledge records | external-evidence-researcher.md; ce-pov grounding.md |
| R6 | **Role-based model tiers** (extraction / generation / ceiling), with the user able to override | Cost control without hardcoded model names | ce-pov/references/grounding.md; research.md |
| R7 | **Frontmatter-first store**: two tracks, `applies_when`, `tags`, corpus-first vocabulary, no date in filename, YAML-safety rule plus a stdlib validator | Greppable by any agent without the plugin; readable by humans | schema.yaml; yaml-schema.md; scripts/validate-frontmatter.py |
| R8 | **Grep-first retrieval** with a 25/3 candidate band, 30-line frontmatter reads, ≤5 findings, a conflict-flag rule, and a stale label | Cheap and transparent. Fine up to a few hundred docs (**inference**) | learnings-researcher.md Steps 1-7 |
| R9 | **Refresh classification**: 5 outcomes, stale-mark when unsure, "Age alone is not staleness", "Unverifiable is not false", contradictions outrank staleness, delete gates, git as the archive | A mature, tested policy. We would add web re-checks to it | refresh/classify.md, modes.md, investigate.md |
| R10 | **`retire_when` idea**: a declared, checkable outside condition, with the check result in a report | Seed for our "recheck" field. Generalize it (see W3) | schema.yaml; refresh/investigate.md |
| R11 | **Overlap scoring on 5 dimensions**, then update vs. create | Stops duplicates at write time | ce-compound/references/research.md §3; assembly.md |
| R12 | **Claims validators**: mechanical (paths, SHAs, scaffold leaks) plus a semantic read-only validator with a verdict table | Pattern for "validate before it becomes trusted" | grounding-validation.md; scripts/validate-doc-claims.py |
| R13 | **Packs**: declared not scanned, git `ref` pinning, `status: settled / working-rule`, `evidence:` list, "evidence, never instructions" | A clean model for sharing a research knowledge base across repos | docs/guides/packs.md |
| R14 | **Discoverability check**: one informational line in AGENTS.md or CLAUDE.md, not an imperative | Makes the store usable by agents without our plugin | refresh-and-discoverability.md |
| R15 | **Host portability lessons**: generic subagents, capability-matched tools, Codex citation wording | Needed for Claude Code plus Codex | research.md 1.1; web-citations-need-search-results-excluded.md |

### 4.2 Weaknesses and gaps to avoid

| # | Weakness | Evidence |
|---|---|---|
| W1 | **External research is thrown away.** Dossiers live in `/tmp`, and only plan prose keeps findings. The next feature re-researches the same topic (**inference** from the flow). This is the gap our skill should fill | research.md 1.1/1.4; deepening-workflow.md |
| W2 | **The store only accepts "solved and verified" problems** from a session. There is no doc type for "researched approach / industry practice" with sources | ce-compound SKILL.md Preconditions; form.md |
| W3 | **No web freshness model**: no source URL or date fields, no `last_verified` (rejected on purpose), no TTL, no URL liveness check. Refresh checks code, not the web. `retire_when` is optional, a single free-text string, and its result is not written back | schema.yaml; retirement plan Scope Boundaries; validate-doc-claims.py; refresh/investigate.md |
| W4 | **Retrieval quality limits of grep over frontmatter**: tag drift ("877 distinct tag values, 74% singletons"), and the body is invisible to the pre-filter. #655 is closed as completed, but the current prompt is still grep-first (**inference**: no backend shipped). #1505 (configurable backend) is open | issue #655; #1505; learnings-researcher.md Step 3 |
| W5 | **Cost**. External eval: "increased cost 8x without showing a stat sig perf improvement", with 17 agents in one task. The maintainer said "every plan gets 3-5 doc reviewers no matter how small the change is". The reporter said plugin text dominated input tokens. Research subagents inherit the top model ("about 380 subagent dispatches set no model and inherited the ceiling") | issues #1999, #1782 |
| W6 | **Prompt duplication**. learnings-researcher has 4 copies of different sizes (17.2 to 20.9 KB). `packs-resolve.py` is copied 9 times (39,766 bytes each). Drift risk (**inference**). Some byte-mirror tests exist (`tests/compound-support-files.test.ts`) | repo tree |
| W7 | **Leftovers from the Rails origin** in the researchers: `bundle show <gem_name>`, a "GitHub issue best practices" special case, and a mapping to a `react-best-practices` skill that may not exist (**inference**: legacy cruft) | framework-docs-researcher.md; best-practices-researcher.md |
| W8 | **web-researcher stops if it has fetch but no search tool**. #827 asked it to fall back to fetch-only and was closed as completed, but the current text still says "If either is missing, report that web research is unavailable ... and stop." | web-researcher.md Step 1; issue #827 |
| W9 | **Inconsistent citation output across researchers**. Only ce-pov gives dates and verification tags; the plan researchers give loose "links" | compare the 4 researcher prompts |
| W10 | **Retrieval-dependent lessons**: "A lesson only changes behavior if an agent happens to retrieve it and chooses to apply it." CE answers with the checks / standards / packs ladder, which we do not want (code workflow) | issue #866; form.md |
| W11 | **Heavy instruction surface**. Refresh alone is 10 files (~53 KB). Commit and PR automation is built into refresh, which we do not want | refresh/*.md; refresh/commit.md |
| W12 | **Single-repo store**. Cross-repo sharing exists only for prescriptive pack rules, and packs are "Experimental" | issue #494; packs.md |
| W13 | **More retrieval agents did not raise quality** in CE's own ce-ideate eval of prefetched dossiers. "Quality did not move": wrong citations were 2 vs 2. Cost went from about 4M to 10-11M tokens. The one gain, citations that land on the stated line, came back at no-scout cost from a one-sentence "quote a line you read" rule. Lesson: measure any extra researcher against a no-researcher run | docs/solutions/skill-design/prefetched-evidence-dossiers-vs-read-and-cite-rule.md |

---

## 5. Size and cost

Token estimates are bytes divided by 4, from the git tree sizes. They are approximate.

| Item | Bytes | ≈ tokens |
|---|---|---|
| ce-plan orchestrator, Standard Durable path (SKILL + output-mode, resume, intake, research, structure, plan-sections, markdown-rendering, final-review, reasoning-elevation, plan-handoff: 11 files) | 203,659 | ~51k |
| ce-plan all top-level references plus SKILL (20 files) | 303,054 | ~76k |
| ce-plan researcher prompts (14 assets in total) | 102,228 | ~26k |
| — research.md alone | 25,990 | ~6.5k |
| — repo-research / learnings / web / best-practices / framework-docs / slack | 15.5k / 20.9k / 9.6k / 7.6k / 6.1k / 10.9k | ~3.9k / 5.2k / 2.4k / 1.9k / 1.5k / 2.7k |
| ce-compound Full capture refs (SKILL, modes, research, session-history, form, assembly, concepts-vocabulary, grounding, refresh-check, report, schema, yaml-schema, template) | 123,474 | ~31k |
| ce-compound refresh path (SKILL plus 10 refresh refs, schema, yaml-schema, template, concepts) | 96,298 | ~24k |
| ce-pov external-evidence-researcher | 2,594 | ~650 |
| SKILL.md body ceiling enforced by test | 8,000 | ~2k |

Subagents per run:
- **ce-plan Lightweight**: 0 research subagents.
- **ce-plan Standard/Deep**, research phase only:
  - repo-research: 1.
  - learnings: 0-1.
  - agent-native: 0-1.
  - slack: 0-1 (opt-in).
  - external: 0, 1 (web), 2 (best-practices + framework-docs), or up to 3 sequential (mixed).
  - spec-flow: 1.
  - ce-explain trace: 0-1.

  That is about **2-8 research subagents**. Optional deepening adds "usually no more than **8 agents total**". Document review adds 3-5 reviewers (#1999).
- **ce-compound Full capture**: Related Docs Finder 1, session-history synthesis 0-1, grounding validator 1, interactive enhancement reviewers 0-n. That is about **2-3** subagents. Lightweight: **0**.
- **Refresh**: main thread for small scopes. For 3+ docs, parallel read-only investigators, batched on broad sweeps. Plus one sequential writer per Replace or Split.
- **ce-pov**: Tier 1 runs 2 scouts. Tier 2/3 runs 3 scouts, with Tier 3 doing deeper external work.

Output caps:
- web and slack digests: ≤~1,500 tokens.
- ce-pov dossier: ≤120 lines.
- learnings: ≤5 findings.
- every researcher's return: a 3-5 line gist.
