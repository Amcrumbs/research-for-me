# Brief: pain points for a "research before implementing + living knowledge base" agent skill

Snapshot date: 2026-12-05. Prefer posts from 2025-06 to today.

## What we plan to build (context only — do not search for this exact product)
A skill/plugin for coding agents (Claude Code, Codex, others) that:
1. **Researches before implementing**: when the agent must build a feature (e.g. "PDF redaction", "rate limiting", "offline sync"), it first finds the common, *proven* industry approaches — with evidence from real code, docs, and failure reports — instead of guessing.
2. **Stores what it learns as a knowledge base** that both the agent and the human can read, kept across sessions and projects.
3. **Keeps that knowledge fresh** by re-checking the web over time ("self-evolving").

## Goal of this pass
Collect **real user pain points with evidence** for three topics, so the skill solves real problems and not imagined ones.

- **T1 — Coding agents implement without good research.** Examples to look for (not limited to): agent reinvents what a library already does; uses outdated or hallucinated APIs; ignores the standard/industry approach; picks a fragile architecture; ignores existing patterns in the repo; "it worked but it's not how anyone does it"; developers forced to paste docs or write "research first" prompts. Also the workarounds people use (Context7, plan mode, CLAUDE.md rules, asking for options first, etc.).
- **T2 — Deep research tools disappoint** (ChatGPT/OpenAI Deep Research, Gemini Deep Research, Perplexity, Claude Research, Grok DeepSearch, hyperresearch, gpt-researcher, open-source DR agents). Examples: fabricated or wrong citations, shallow or SEO/AI-slop sources, outdated facts, misses key sources, too long / not actionable, cannot verify, results not reusable later, cost and waiting time, ignores the user's context or codebase.
- **T3 — Agent memory / knowledge bases / self-learning go wrong** (CLAUDE.md, AGENTS.md, memory features, Cursor rules, Compound Engineering `ce-compound`, claude-reflect, self-learning skills, Obsidian/Notion-as-memory setups). Examples: stale knowledge, bloat, contradictions, context pollution, wrong lessons learned, no source or date, humans cannot read or curate it, not shared between tools (Claude vs Codex) or teammates, no way to know whether it helped.

## Channels — cover every one, record each search in coverage.md
Reddit (r/ClaudeAI, r/ClaudeCode, r/ChatGPTCoding, r/cursor, r/codex, r/OpenAI, r/LocalLLaMA, r/ExperiencedDevs, r/programming, r/webdev, r/ChatGPTPro, r/perplexity_ai) · Hacker News (use `https://hn.algolia.com/api/v1/search?query=...&tags=comment` and `tags=story`) · X/Twitter (public pages or search-indexed copies only) · LinkedIn (public posts / articles via search only) · GitHub issues and discussions (anthropics/claude-code, openai/codex, cursor, EveryInc/compound-engineering-plugin, jordan-gibbs/hyperresearch, assafelovic/gpt-researcher) · blogs, newsletters, dev.to, Medium · YouTube video titles/descriptions if useful.
Use several query variants per topic, including the users' own words ("keeps using deprecated", "reinventing the wheel", "hallucinated citations", "CLAUDE.md too long", "memory is stale"...). Snowball: when a post uses a good phrase, search that phrase too.

## Evidence rules
- Open each original post. A search snippet is never evidence. Quote exactly (max 40 words).
- `date` = the post's date. `engagement` = upvotes / likes / comments / 👍 as shown, else blank.
- `type`: `user report` (it happened to them) / `opinion` / `feature request` / `vendor claim`.
- Do not log in anywhere, do not use any personal browser profile or account. If a channel is blocked or needs login, write `blocked` in coverage.md and move on.
- Never include personal data beyond the public username needed to identify the post (prefer no username).

## Outputs — write only inside OUT (given below)
1. `painpoints.csv` with header
   `id,topic,pain,quote,url,date,platform,engagement,type,workaround,found_by`
   (`topic` = T1/T2/T3; `pain` = short label in English, ≤8 words; `workaround` = what the user did about it, if stated). **At least 60 rows, at least 15 per topic, unique URLs.**
2. `coverage.md`: one row per search: `channel | query | date | hits seen | status (ok / zero / blocked / capped)`.
3. `summary.md`:
   - per topic: pain clusters ranked by number of independent posts (and total engagement), each with 2–3 example URLs;
   - workarounds people already use, and which existing tools claim to solve which pain;
   - pains that nothing seems to solve (your inference — mark it as inference);
   - blocked channels and other blind spots.

## Verify before finishing
`python3 -c "import csv,collections;r=list(csv.DictReader(open('painpoints.csv')));print(len(r),collections.Counter(x['topic'] for x in r),len({x['url'] for x in r}))"` — total ≥60, each topic ≥15, URL count equals row count.
