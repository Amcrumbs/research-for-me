# Pain-point summary (claude pass, snapshot 2026-12-05)

(Saved by the coordinator from the subagent's reply; the subagent's own Write was blocked by the harness.)

104 rows (T1 29, T2 28, T3 47), unique URLs. Every quote was taken from the original via HN Algolia item API, GitHub API, PullPush Reddit archive, Cursor forum JSON API, or the fetched page. Engagement = rough sum of points + comments + 👍; not comparable across platforms. Reddit scores are archive snapshots near posting time (underestimated). Clusters ranked by post count, then engagement.

## T1 — Agents implement without research
1. **Outdated / deprecated / hallucinated APIs** (stale training data, mixed versions, old endpoints/scopes) — 13 posts, ~27
   - https://www.reddit.com/r/cursor/comments/1u5gqo5/how_are_you_handling_outdated_api_docs_when_using/
   - https://github.com/anthropics/claude-code/issues/34689
   - https://github.com/anthropics/claude-code/issues/53993
2. **Ignores or duplicates existing repo code/patterns** (parallel copies, reintroduces fixed bugs) — 6 posts, ~225
   - https://www.reddit.com/r/ExperiencedDevs/comments/1qjbipc/ai_code_vs_human_code_a_small_anectodal_case_study/
   - https://github.com/anthropics/claude-code/issues/87532
   - https://github.com/anthropics/claude-code/issues/72191
3. **Reinvents instead of reusing libraries / native features / OSS** — 6 posts, ~5
   - https://news.ycombinator.com/item?id=47286385
   - https://news.ycombinator.com/item?id=45775963
   - https://jedi.be/blog/2026/building-my-own-tools-instead-of-reusing/
4. **No research/evaluation before choosing** (users must force it; Context7 noise; web search off by default; tool choice = training-data popularity) — 4 posts, ~101
   - https://github.com/openai/codex/issues/3139
   - https://news.ycombinator.com/item?id=46866331
   - https://news.ycombinator.com/item?id=47543277

## T2 — Deep research tools disappoint
1. **Fabricated / unsupported citations and facts** (~1 in 6 citations don't support the claim; 3–13% of cited URLs hallucinated) — 10 posts, ~30
   - https://www.reddit.com/r/ChatGPTPro/comments/1ugussz/i_pay_for_pro_mostly_for_deep_research_and_ive/
   - https://news.ycombinator.com/item?id=48785469
   - https://arxiv.org/abs/2605.06635
2. **Low-quality / irrelevant / SEO / shallow sources** — 6 posts, ~944
   - https://trellner.com/reports/manufactured-sources-behind-ai-recommendations/ (HN 519 points)
   - https://www.reddit.com/r/ChatGPTPro/comments/1q4go5u/why_deep_research_is_so_shallow_now_what_am_i/
   - https://github.com/assafelovic/gpt-researcher/pull/2168
3. **Cost, usage caps, silent failures, quality drops** — 3 posts, ~192
   - https://www.reddit.com/r/perplexity_ai/comments/1v0zre2/just_canceled_perplexity_pro_the_quality_drop_and/
   - https://www.reddit.com/r/perplexity_ai/comments/1uvp973/max_200_a_month_and_limited_deep_research_to_5_a/
4. **Results not reusable; cannot build on earlier research** — 3 posts, ~109
   - https://news.ycombinator.com/item?id=47246527
   - https://www.reddit.com/r/ChatGPTPro/comments/1ru6lbv/oneclick_export_from_chatgpt_to_notebooklm_deep/
5. **Sounds authoritative, checking is manual and costly** — 3 posts, ~37
   - https://www.reddit.com/r/perplexity_ai/comments/1v6msfa/grading_perplexity_claude_and_gemini_deep_research/
   - https://news.ycombinator.com/item?id=47289837
6. **Verbose, padded, ignores requested format** — 3 posts, ~2
   - https://news.ycombinator.com/item?id=46420437
   - https://news.ycombinator.com/item?id=49741677

More retrieval does not fix accuracy: one paper shows fact-check accuracy falling ~42% as tool calls go from 2 to 150. No post complained that deep research ignores the user's codebase (inference: people don't use DR tools for coding).

## T3 — Memory, knowledge bases, self-learning go wrong
1. **Stale memory/docs treated as current truth** (no freshness signal; nothing re-checks after refactors, moves, model upgrades, line changes) — 17 posts, ~63
   - https://www.reddit.com/r/ClaudeAI/comments/1vl9nxe/your_claude_memory_files_are_lying_to_you_and_you/
   - https://github.com/anthropics/claude-code/issues/59111
   - https://github.com/EveryInc/compound-engineering-plugin/issues/2090
2. **Rules/memory ignored or fading during a session** — 9 posts, ~685
   - https://github.com/anthropics/claude-code/issues/2544
   - https://github.com/anthropics/claude-code/issues/33603
   - https://arxiv.org/abs/2607.25398 (HN 325 points)
3. **Knowledge doesn't carry across tools, teammates, machines, projects, sessions** — 7 posts, ~5808
   - https://github.com/anthropics/claude-code/issues/6235 (5197 👍)
   - https://github.com/anthropics/claude-code/issues/38536
   - https://github.com/EveryInc/compound-engineering-plugin/issues/494
4. **Bloat, size limits, context pollution** (silent truncation at 32 KB; append-only self-learning) — 7 posts, ~37
   - https://github.com/openai/codex/issues/13386
   - https://github.com/BayramAnnakov/claude-reflect/issues/12
5. **Contradictions and wrong lessons learned** — 5 posts, ~13
   - https://www.reddit.com/r/ClaudeAI/comments/1vklg6u/my_memory_tool_for_coding_agents_made_things/ (33% failures with memory vs 17% without)
   - https://github.com/BayramAnnakov/claude-reflect/pull/44
6. **No way to know if it helped; lessons don't change behavior** — 2 posts, ~1
   - https://news.ycombinator.com/item?id=49950536
   - https://github.com/EveryInc/compound-engineering-plugin/issues/866

Cluster 6 is small, but those who measured found bad numbers: a saved rule followed 72% of the time (claude-code #105867); best model passed 36% of trials following a long handbook.

## Workarounds people already use
- Fresh docs by hand: paste docs, "no deprecated APIs" rules, bump to latest, custom MCPs exposing schemas.
- Forcing research/reuse: "explicitly tell it to research existing code", plan-then-approve, point at existing files/projects, "revisit and simplify", smart model reviews while cheap model implements.
- Checking DR: open every cited link, run 3–4 DR tools and compare, second-model judge, own grading rubric.
- Maintaining memory by hand: pruning ("delete any line whose prevented failure you can't name"), minimal AGENTS.md pointing to focused files, workflows into Skills, symlink CLAUDE.md↔AGENTS.md, re-review after model releases, A/B a real task with files archived, pre-commit hooks updating docs, Cursor alwaysApply, hooks/deterministic checks instead of prose rules.

## Tools and the pain they claim to solve (vendor claims, unverified)
- T1 outdated APIs: Context7 (claims old-API answers 43/94 → 9/94), vibe-rules, Nia, docmancer.
- T1 reinvention: "Don't Reinvent the Wheel" / programming-advisor skill.
- T2 citations: urlhealth, gpt-researcher source filtering + provenance verifier, hyperresearch citecheck, NotebookLM export, Claude Code + Obsidian research skill.
- T3 memory: CodeYam Memory, mex check, audit-memory skill, Kage, Memory Guardian, neuron, Knowns, SpecLock, RuleCloud, cursor-doctor, agnix, claude-reflect, Compound Engineering refresh, Claude Code memory timestamps.

## Pains nothing seems to solve (inference)
1. Research that ends in a decision (compare proven approaches, libraries, failure reports before coding).
2. Fresh + verified knowledge in one place (sources + check date, re-verified against web and code).
3. A built-in way to measure whether knowledge helps.
4. One knowledge store shared across Claude, Codex, ChatGPT, teammates, machines.
5. Turning a captured lesson into enforced behavior (hook/check) — still manual.

## Blocked channels and blind spots
- Reddit direct access blocked (403 / login / fetch refused) → PullPush archive, which ends ~2026-10-13; scores are early snapshots; "[removed]" posts skipped.
- X/Twitter and LinkedIn: login redirects / HTTP 999; `site:` searches returned nothing usable → 0 rows.
- YouTube: 1 row from a third-party description page; no transcripts.
- cursor/cursor GitHub: 0 issue hits; covered forum.cursor.com instead (3 rows).
- Bias: GitHub over-represents Claude Code/Codex power users; HN leans skeptical; many T3 posts are fix-it tool launches (vendor claim), which may inflate how common the problems look.
