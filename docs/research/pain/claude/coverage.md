# Coverage log (claude pass, 2026-12-05)

One row per search. `capped` = result page limit reached (HN 20, GitHub 25, PullPush 25, Discourse 50). Reddit was read through the PullPush public archive because reddit.com blocks unauthenticated scripts; Reddit scores in the CSV are archive snapshots (taken near post time, so usually low).

| # | channel | query | date | hits seen | status |
|---|---|---|---|---|---|
| 1 | Hacker News (Algolia comment) | claude code deprecated API | 2026-12-05 | 11 | ok |
| 2 | Hacker News (Algolia comment) | reinventing the wheel claude code | 2026-12-05 | 20 | capped |
| 3 | Hacker News (Algolia comment) | agent hallucinated API library | 2026-12-05 | 13 | ok |
| 4 | Hacker News (Algolia comment) | keeps using deprecated | 2026-12-05 | 20 | capped |
| 5 | Hacker News (Algolia comment) | cursor outdated library version | 2026-12-05 | 0 | zero |
| 6 | Hacker News (Algolia comment) | context7 docs agent | 2026-12-05 | 20 | capped |
| 7 | Hacker News (Algolia comment) | LLM training cutoff old version library agent | 2026-12-05 | 0 | zero |
| 8 | Hacker News (Algolia comment) | ignores existing patterns codebase agent | 2026-12-05 | 1 | ok |
| 9 | Hacker News (Algolia comment) | wrote its own implementation instead of using library | 2026-12-05 | 15 | ok |
| 10 | Hacker News (Algolia comment) | research first before implementing agent prompt | 2026-12-05 | 1 | ok |
| 11 | Hacker News (Algolia comment) | svelte 5 runes LLM keeps | 2026-12-05 | 0 | zero |
| 12 | GitHub issues (anthropics/claude-code) | outdated deprecated API training data | 2026-12-05 | ERR | ok |
| 13 | GitHub issues (anthropics/claude-code) | web search docs before implementing | 2026-12-05 | ERR | ok |
| 14 | GitHub issues (anthropics/claude-code) | reinvents existing library | 2026-12-05 | ERR | ok |
| 15 | GitHub issues (anthropics/claude-code) | outdated deprecated API training | 2026-12-05 | 5 | ok |
| 16 | GitHub issues (anthropics/claude-code) | search documentation before implementing | 2026-12-05 | 25 | capped |
| 17 | GitHub issues (anthropics/claude-code) | reinvent library | 2026-12-05 | 11 | ok |
| 18 | GitHub issues (anthropics/claude-code) | deprecated API outdated knowledge | 2026-12-05 | 5 | ok |
| 19 | GitHub issues (anthropics/claude-code) | hallucinated API method does not exist | 2026-12-05 | 25 | capped |
| 20 | GitHub issues (anthropics/claude-code) | ignores existing code patterns duplicates | 2026-12-05 | 25 | capped |
| 21 | Reddit (PullPush archive, r/ClaudeCode, submission) | deprecated | 2026-12-05 | 25 | capped |
| 22 | Reddit (PullPush archive, r/cursor, submission) | outdated docs | 2026-12-05 | 15 | ok |
| 23 | Reddit (PullPush archive, r/ClaudeAI, submission) | reinventing the wheel | 2026-12-05 | 25 | capped |
| 24 | Reddit (PullPush archive, r/ChatGPTCoding, submission) | context7 | 2026-12-05 | 24 | ok |
| 25 | Web search (general) | Claude Code "reinventing the wheel" instead of using existing library blog 2026 | 2026-12-05 | 19 | ok |
| 26 | Web search (general) | AI coding agent uses outdated deprecated API "training cutoff" developers frustrated 2025 | 2026-12-05 | 17 | ok |
| 27 | Blog (feedbagel/fireflysentinel) | Claude 3000 lines instead of pywikibot (original) | 2026-12-05 | 0 | zero |
| 28 | Forum (forum.cursor.com) | Outdated Programming Knowledge for all Models | 2026-12-05 | 1 (2025-04, outside window, not used) | ok |
| 29 | X/Twitter (via web search site:x.com) | Claude Code keeps using deprecated API docs outdated | 2026-12-05 | 0 X results (site filter ignored) | zero |
| 30 | LinkedIn (via web search site:linkedin.com) | AI coding agent outdated APIs research before implementing | 2026-12-05 | 1 thin profile page | ok |
| 31 | Blog (dev.to markk40123) | deprecated pandas APIs postmortem | 2026-12-05 | 404 | ok |
| 32 | GitHub issues (openai/codex) | outdated library version docs | 2026-12-05 | 9 | ok |
| 33 | GitHub issues (openai/codex) | AGENTS.md ignored | 2026-12-05 | 25 | capped |
| 34 | GitHub issues (openai/codex) | memory stale | 2026-12-05 | 25 | capped |
| 35 | GitHub issues (anthropics/claude-code) | CLAUDE.md ignored instructions | 2026-12-05 | 25 | capped |
| 36 | GitHub issues (anthropics/claude-code) | auto memory wrong outdated | 2026-12-05 | 25 | capped |
| 37 | GitHub issues (anthropics/claude-code) | CLAUDE.md too long context | 2026-12-05 | 25 | capped |
| 38 | Hacker News (Algolia comment) | deep research citations wrong | 2026-12-05 | 5 | ok |
| 39 | Hacker News (Algolia comment) | deep research hallucinated | 2026-12-05 | 20 | capped |
| 40 | Hacker News (Algolia comment) | perplexity sources wrong | 2026-12-05 | 14 | ok |
| 41 | Hacker News (Algolia comment) | gemini deep research report | 2026-12-05 | 20 | capped |
| 42 | Hacker News (Algolia story) | Perplexity cites them best software pages | 2026-12-05 | 1 | ok |
| 43 | Reddit (PullPush archive, r/ChatGPTPro, submission) | deep research citations | 2026-12-05 | 9 | ok |
| 44 | Reddit (PullPush archive, r/OpenAI, submission) | deep research hallucinated | 2026-12-05 | 3 | ok |
| 45 | Reddit (PullPush archive, r/perplexity_ai, submission) | sources wrong | 2026-12-05 | 25 | capped |
| 46 | Reddit (PullPush archive, r/perplexity_ai, submission) | deep research | 2026-12-05 | 25 | capped |
| 47 | Reddit (PullPush archive, submission) | deep research disappointed | 2026-12-05 | 25 | capped |
| 48 | GitHub issues (assafelovic/gpt-researcher) | hallucinat | 2026-12-05 | 0 | zero |
| 49 | GitHub issues (assafelovic/gpt-researcher) | sources | 2026-12-05 | 25 | capped |
| 50 | GitHub issues (assafelovic/gpt-researcher) | citations | 2026-12-05 | 25 | capped |
| 51 | GitHub issues (jordan-gibbs/hyperresearch) | hallucinat | 2026-12-05 | 0 | zero |
| 52 | GitHub issues (jordan-gibbs/hyperresearch) | sources | 2026-12-05 | 25 | capped |
| 53 | GitHub issues (jordan-gibbs/hyperresearch) | citations | 2026-12-05 | 21 | ok |
| 54 | GitHub issues (assafelovic/gpt-researcher) | irrelevant | 2026-12-05 | 4 | ok |
| 55 | GitHub issues (assafelovic/gpt-researcher) | report quality | 2026-12-05 | 25 | capped |
| 56 | GitHub issues (assafelovic/gpt-researcher) | outdated | 2026-12-05 | 5 | ok |
| 57 | Hacker News (Algolia comment) | CLAUDE.md too long | 2026-12-05 | 20 | capped |
| 58 | Hacker News (Algolia comment) | CLAUDE.md bloated | 2026-12-05 | 20 | capped |
| 59 | Hacker News (Algolia comment) | agent memory stale | 2026-12-05 | 20 | capped |
| 60 | Hacker News (Algolia comment) | cursor rules ignored | 2026-12-05 | 17 | ok |
| 61 | Hacker News (Algolia comment) | AGENTS.md evals | 2026-12-05 | 20 | capped |
| 62 | GitHub issues (EveryInc/compound-engineering-plugin) | compound | 2026-12-05 | 25 | capped |
| 63 | GitHub issues (EveryInc/compound-engineering-plugin) | learnings stale | 2026-12-05 | 25 | capped |
| 64 | GitHub issues (EveryInc/compound-engineering-plugin) | docs/solutions | 2026-12-05 | 25 | capped |
| 65 | GitHub issues (BayramAnnakov/claude-reflect) | stale | 2026-12-05 | 5 | ok |
| 66 | GitHub issues (BayramAnnakov/claude-reflect) | wrong learning | 2026-12-05 | 6 | ok |
| 67 | GitHub issues (BayramAnnakov/claude-reflect) | CLAUDE.md bloat | 2026-12-05 | 0 | zero |
| 68 | Reddit (PullPush archive, r/ClaudeCode, submission) | CLAUDE.md ignored | 2026-12-05 | 25 | capped |
| 69 | Reddit (PullPush archive, r/ClaudeAI, submission) | memory stale | 2026-12-05 | 25 | capped |
| 70 | Reddit (PullPush archive, r/codex, submission) | AGENTS.md | 2026-12-05 | 25 | capped |
| 71 | Reddit (PullPush archive, r/ClaudeCode, submission) | obsidian memory | 2026-12-05 | 25 | capped |
| 72 | Reddit (PullPush archive, r/cursor, submission) | rules ignored | 2026-12-05 | 25 | capped |
| 73 | Reddit (PullPush archive, r/ExperiencedDevs, submission) | AI reinvent library | 2026-12-05 | 3 | ok |
| 74 | Reddit (PullPush archive, r/webdev, submission) | AI outdated | 2026-12-05 | 25 | capped |
| 75 | Reddit (PullPush archive, r/programming, submission) | agent hallucinated library | 2026-12-05 | 1 | ok |
| 76 | Reddit (PullPush archive, r/ClaudeAI, submission) | plan mode research | 2026-12-05 | 25 | capped |
| 77 | Reddit (PullPush archive, r/LocalLLaMA, submission) | deep research | 2026-12-05 | 25 | capped |
| 78 | Reddit (PullPush archive, r/ChatGPTPro, submission) | deep research sources | 2026-12-05 | 25 | capped |
| 79 | Hacker News (Algolia comment) | paste the docs into claude | 2026-12-05 | 20 | capped |
| 80 | Hacker News (Algolia comment) | plan mode claude research first | 2026-12-05 | 9 | ok |
| 81 | Hacker News (Algolia comment) | llms.txt agent docs outdated | 2026-12-05 | 1 | ok |
| 82 | Hacker News (Algolia comment) | not how anyone does it LLM | 2026-12-05 | 20 | capped |
| 83 | Hacker News (Algolia story) | Handbook.md long policy documents do not reliably govern agents | 2026-12-05 | 1 | ok |
| 84 | LinkedIn (direct search page) | claude code memory | 2026-12-05 | blocked (307 login redirect) | blocked |
| 85 | LinkedIn (search-indexed profile post, lt.linkedin.com) | Giant AGENTS.md is a trap for larger codebases | 2026-12-05 | blocked (HTTP 999 on fetch) | blocked |
| 86 | Web search (general) | linkedin.com/posts Claude Code CLAUDE.md memory stale AGENTS.md problem | 2026-12-05 | 19 (0 LinkedIn /posts pages) | ok |
| 87 | X/Twitter (direct) | x.com/search claude code deprecated | 2026-12-05 | blocked (307 login redirect) | blocked |
| 88 | Web search (general) | "deep research" fabricated citations study 2026 OpenAI Gemini Perplexity sources accuracy | 2026-12-05 | 10 | ok |
| 89 | YouTube (via web search) | youtube deep research disappointing OR hallucinated video 2026 | 2026-12-05 | 19 (video pages mostly secondhand summaries) | ok |
| 90 | Blog (jacobawohl substack) | Why AI Deep Research products all suck | 2026-12-05 | 1 (2025-02, outside window, not used) | ok |
| 91 | Reddit (PullPush archive, r/ClaudeCode, comment) | reinventing the wheel | 2026-12-05 | 25 | capped |
| 92 | Reddit (PullPush archive, r/ClaudeAI, comment) | deprecated version | 2026-12-05 | 25 | capped |
| 93 | Reddit (PullPush archive, r/ChatGPTCoding, comment) | outdated documentation | 2026-12-05 | 9 | ok |
| 94 | GitHub issues (cursor/cursor) | rules ignored | 2026-12-05 | 0 | zero |
| 95 | GitHub issues (cursor/cursor) | docs outdated | 2026-12-05 | 0 | zero |
| 96 | Forum (forum.cursor.com Discourse search) | rules ignored after:2025-06-01 | 2026-12-05 | 50 (capped) | capped |
| 97 | Forum (forum.cursor.com Discourse search) | outdated documentation after:2025-06-01 | 2026-12-05 | 41 | ok |
| 98 | Reddit (direct, www.reddit.com search.json) | deprecated (r/ClaudeAI) | 2026-12-05 | blocked (403 network security) | blocked |
| 99 | Reddit (direct, old.reddit.com search) | deprecated (r/ClaudeAI) | 2026-12-05 | blocked (302 to login) | blocked |
| 100 | Reddit (WebFetch www.reddit.com) | r/ClaudeAI post page | 2026-12-05 | blocked (fetch refused) | blocked |
| 101 | Reddit (PullPush archive, r/ClaudeAI, submission) | CLAUDE.md too long | 2026-12-05 | 3 (connectivity test) | ok |
| 102 | GitHub repo search | claude-reflect | 2026-12-05 | 5 | ok |
