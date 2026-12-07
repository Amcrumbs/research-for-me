---
name: competitor-census
description: Find every existing tool that already does what a software idea does ("I want to build X — who already built it?"), with numbers verified by API. Use when the user asks whether an idea, tool, library, plugin, skill or MCP already exists, who the competitors are, how many stars/downloads they have, or what gap is left. Not for general news or market research.
---

# Competitor census

Goal: a **complete** and **checked** list of existing tools for one idea, plus the gap that is left.
Two failure modes to beat: **missing tools** (one pass always misses many — in our first trial one agent missed 18 of 27 direct competitors, the other missed 5) and **wrong numbers or wrong readings** (snippets, stale counts, demos mistaken for real incidents).

Work in a folder `census-<slug>/` (ask the user where, default: current directory or a scratch dir). Script: `scripts/census.py` (Python 3 stdlib + the `gh` CLI for GitHub). Run `python3 scripts/census.py -h`. Self-check: `python3 scripts/test_census.py --net`.

## 1. Brief (before any search)
Write `brief.md`:
- The idea in one sentence, and 3–5 features that define it (e.g. F1 lists ports, F2 maps to worktree …).
- **Direct competitor** = which features it must have. **Near competitor** = which partial overlaps count.
- What is already known (names, numbers) — to be re-checked, not trusted.
- Output wanted and the date of the snapshot.
If the scope is genuinely ambiguous, ask the user at most 3 short questions. Otherwise state your assumptions in the brief and continue.

## 2. Plan: channels × query variants
- `queries.txt` — **GitHub only**, one short probe per line (2–4 words; long sentences hit the result cap and match noise). At least 25: synonyms, feature words, problem words ("port already in use"), user words, product-type words (CLI, TUI, menu bar, extension, MCP, skill, plugin), other languages if users are global.
- `coverage.md` — every other search, one row each: `channel | query | date | hits | status (ok / zero / capped / blocked)`. Section 4 of the report is built from it.

Default channels — skip one only with a reason in the report:
GitHub repos · **GitHub code search for SKILL.md** (skills live inside bundles that repo search never shows) · **skill and MCP catalogs** (skills.sh, smithery.ai, mcpmarket, claudepluginhub, tessl, awesome-* lists) · npm · PyPI · crates.io · Homebrew · VS Code Marketplace · Raycast Store · Chrome Web Store · Mac App Store / Product Hunt · Show HN (`hn.algolia.com/api/v1/search?tags=show_hn&query=…`) · Reddit · blogs and docs (web search) · official vendor docs and changelogs (is the platform itself shipping it?).

## 3. Search — read originals, not snippets
- GitHub repos: `python3 scripts/census.py sweep queries.txt --out github.json` (stars-sorted + best-match, logs every query and result count).
- Skills in bundles: `python3 scripts/census.py skills queries.txt --out skills.json` (groups copies of the same skill folder across forks and lists).
- Other channels: the host's web search **and open the actual pages** (Claude Code: WebSearch then WebFetch; Codex: web search in `live` mode, or `codex --search`). A search snippet is never evidence.
- **Triage by reading, not by keyword filter.** Read the description of every result above a star floor you choose (say 20) and every result hit by ≥2 queries. A regex on feature words dropped the #1 competitor in our trial — its tagline was "Pre-build reality check".
- **Snowball.** After round 1, collect the words competitors use about themselves ("prior art", "search-first", "build or reuse", "don't reinvent", "reality check") and run them as a new round in every channel. Repeat until a round adds no new direct competitor.
- If the host supports subagents, give each channel to its own subagent in parallel; otherwise go channel by channel.
- Put every plausible candidate in `candidates.csv`. Keep small ones — a 1-star repo that does exactly the idea matters more than a 10k-star neighbor.

`candidates.csv` columns: `name,url,repo,npm,channel,category,direct,metric_claimed,summary,evidence_url,found_by`
(`repo` = `owner/name` if on GitHub, for a bundled skill the parent repo; `npm` = package name if any; `direct` = yes/near/no; `metric_claimed` with its unit, e.g. `837 stars` or `11.6M downloads` = npm last month; `found_by` = who found it, e.g. `claude`, `codex`, `gpt`).

## 4. Evidence ledger
For each claim that will appear in the report (a feature, an incident, a number), record in `ledger.md`: claim → URL → short quote → date → type (`fact` / `user report` / `demo` / `feature request` / `vendor claim` / `estimate`).
Read the full original before choosing the type. A synthetic demo is not an incident; a feature request is not a shipped feature; a README claim is a vendor claim until source or docs confirm it.
PyPI / crates / store numbers are not fetched by the script: record them here with the endpoint URL and date.

## 5. Verify and cross-check (required, not optional)
- `python3 scripts/census.py verify candidates.csv --out verified.csv` re-fetches GitHub stars / created / pushed and npm last-month downloads (each provider separately), records the UTC time and endpoint, and flags renames, failed lookups and `metric_claimed` off by >10% (a claimed 0 counts).
- For features that decide `direct=yes`, open the source or docs (not only the README tagline).
- **Independent second pass**: write `handoff-prompt.md` (brief + channels + CSV columns, *without* your candidate list) for another agent, or for ChatGPT/Gemini Deep Research run by the user. Keep each pass in its own folder, then
  `python3 scripts/census.py merge claude/verified.csv codex/verified.csv --out merged.csv`
  — it prints how many each pass found alone and missed, keeps the metric columns, and marks `direct` disagreements in `conflict`. Then `verify merged.csv` again so every number has the same timestamp, and settle each conflict by reading the source.
- Do not automate the user's logged-in ChatGPT/Gemini web app; consumer terms forbid programmatic extraction. The user runs it and gives you the result.

## 6. Stop rule and report
Stop only when every channel was searched (or skipped with a reason), the last snowball round added no new direct competitor, and every sub-question has ≥2 independent sources or is marked **unknown**.
`report.md`:
1. Answer in 3 lines: is the idea taken / partly taken / open, and the closest 3 competitors.
2. Direct competitors table (verified numbers, date, what they cover per feature F1…Fn).
3. Near competitors and platform built-ins.
4. Coverage: channels × candidates found (from `coverage.md`); overlap between independent passes ("pass A missed N, pass B missed M").
5. The gap left, stated as features nobody covers, with the evidence level.
6. Unverified items and known blind spots.
Separate **facts (with URL + date)**, **estimates**, and **recommendations**.
