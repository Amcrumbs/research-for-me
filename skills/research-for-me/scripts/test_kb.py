#!/usr/bin/env python3
"""Self-check for kb.py (offline: sources are local file:// pages). Run: python3 test_kb.py"""
import importlib.util, json, os, re, subprocess, sys, tempfile

KB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb.py")

ENTRY = """---
title: Resumable file uploads
question: How do web apps let large uploads resume after a network drop?
status: draft
created: 2026-12-01
verified_at: 2026-12-01
review_by: {review_by}
volatility: medium
stack: [python]
tags: [upload, tus]
---
# Resumable file uploads

## Answer
Use the tus protocol [E1] or S3 multipart uploads [E2].

## Approaches
| Approach | Who uses it | Fits when | Known problems | Maturity |
|---|---|---|---|---|
| tus | many [E1] | any server | {cite} | high |

## Evidence
### E1 · fact · 2026-12-01
Claim: tus is an open protocol for resumable uploads.
Source: {page}
Quote: "tus is an open protocol for resumable file uploads"

### E2 · code · 2026-12-01
Claim: S3 supports multipart uploads.
Source: {page}
Quote: "this sentence is not on the page"

## Unknown
Nothing checked about browsers.
"""


def run(*args, env):
    return subprocess.run([sys.executable, "-I", KB, *args], capture_output=True, text=True, env=env)


def isolated_env(kb_root, home_dir):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CONFIG_DIR", "CODEX_HOME")}
    env["RESEARCH_KB"] = kb_root
    env["HOME"] = home_dir
    return env


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


with tempfile.TemporaryDirectory() as d:
    empty_home = os.path.join(d, "empty-home")
    os.makedirs(empty_home)
    env = isolated_env(d, empty_home)
    page = os.path.join(d, "page.html")
    open(page, "w").write("<html><script>var x=1</script><body><p>tus is an <b>open protocol</b> for resumable\n file uploads."
                          + " filler" * 100 + "</p></body></html>")
    r = run("init", env=env)
    assert r.returncode == 0 and os.path.exists(f"{d}/method-notes.md") and os.path.exists(f"{d}/INDEX.md"), r
    assert "KB ready at" in r.stdout and "kb.py sources add" in r.stdout, r.stdout
    assert not os.path.exists(f"{d}/sources.json") and not os.path.exists(f"{d}/context.md")

    good = f"{d}/topics/resumable-uploads.md"
    open(good, "w").write(ENTRY.format(review_by="2027-06-01", page="file://" + page, cite=""))
    r = run("check", good, env=env)
    out = r.stdout
    assert r.returncode == 0, out
    assert "quote found 1" in out and "quote missing 1" in out and "E2: quote not found" in out, out  # HTML tags stripped, real miss caught

    # quote only present as JSON inside <script> (docs sites like Stripe); evidence-only lens file
    js = os.path.join(d, "js.html")
    open(js, "w").write('<html><body>' + "nav " * 100 + '<script>window.__DATA__={"body":"Return a 2xx status code \\u0026 retry later"}</script></body></html>')
    lens = f"{d}/lens-L1.md"
    open(lens, "w").write(f'## L1 official docs\n### E1 · fact · 2026-12-01\nClaim: x\nSource: file://{js}\nQuote: "Return a 2xx status code & retry later"\n')
    r = run("check", lens, "--evidence-only", env=env)
    assert r.returncode == 0 and "quote found 1" in r.stdout, r.stdout

    # plain source file: '<' / '>' are code, not tags
    code = os.path.join(d, "lib.py")
    open(code, "w").write("# helper\n" + "x = 1\n" * 80 + "if len(items) > 0 and size < limit:\n    flush()\n")
    open(lens, "w").write(f'### E1 · code · 2026-12-01\nClaim: x\nSource: file://{code}\nQuote: "if len(items) > 0 and size < limit:"\n')
    r = run("check", lens, "--evidence-only", env=env)
    assert r.returncode == 0 and "quote found 1" in r.stdout, r.stdout

    r = run("find", "file://" + page, "open", "protocol", env=env)
    assert r.returncode == 0 and '"tus is an open protocol for resumable file uploads.' in r.stdout, r.stdout
    assert run("find", "file://" + page, "kubernetes", env=env).returncode == 1

    bad = f"{d}/topics/bad.md"
    open(bad, "w").write(ENTRY.format(review_by="2020-01-01", page="file://" + page, cite="[E9]").replace("status: draft", "status: maybe"))
    r = run("check", bad, "--offline", env=env)
    assert r.returncode == 1 and "[E9] is cited but has no evidence block" in r.stdout and "status must be one of" in r.stdout, r.stdout

    r = run("search", "upload", env=env)
    assert r.stdout.splitlines()[0].split()[1] == "topics/bad.md" or "resumable-uploads.md" in r.stdout, r.stdout
    assert "NEEDS REVIEW: review_by 2020-01-01 passed" in r.stdout, r.stdout
    assert "no entries match" in run("search", "kubernetes", env=env).stdout

    r = run("stale", env=env)
    assert "topics/bad.md: review_by 2020-01-01 passed" in r.stdout and "1 entries need review" in r.stdout, r.stdout
    r = run("index", env=env)
    idx = open(f"{d}/INDEX.md").read()
    assert "2 entries, 1 need review" in idx and "[Resumable file uploads](topics/resumable-uploads.md)" in idx, idx

# Cross-agent memory discovery, parsing, chunking, dedup, and sources CLI
with tempfile.TemporaryDirectory() as d:
    kb_root = os.path.join(d, "kb")
    home = os.path.join(d, "home")
    os.makedirs(home)
    env = isolated_env(kb_root, home)
    home_enc = re.sub(r"[^A-Za-z0-9-]", "-", os.path.abspath(home))

    # 1. Claude Code memories: nested metadata, flat, frontmatter-less, bilingual pair, subdir, link-index MEMORY.md
    cproj = os.path.join(home, ".claude", "projects", f"{home_enc}-work-payments-api", "memory")
    write_file(f"{cproj}/MEMORY.md", "# Index\n- [Stripe](stripe.md) — webhook retries\n- [ZH](stripe.zh.md) — 中文\n")
    write_file(f"{cproj}/stripe.md",
               "---\nname: Stripe C# & #123 retry\ndescription: Handle #42 duplicate webhook events\n"
               "metadata:\n  type: project\n  modified: 2026-12-10T14:22:00Z\n---\n"
               "Stripe sometimes sends duplicate refund events.\n")
    write_file(f"{cproj}/stripe.zh.md",
               "---\nname: Stripe C# & #123 retry\ndescription: 处理 #42 支付回调去重\n"
               "metadata:\n  type: project\n  modified: 2026-12-10T14:22:00Z\n---\n"
               "支付回调需要按业务幂等键去重。\n")
    write_file(f"{cproj}/flat.md", "---\nname: Flat feedback\ntype: feedback\n---\nAlways pin migration versions.\n")
    write_file(f"{cproj}/no-fm.zh.md", "# 断点续传笔记\n\n大文件上传建议使用分片断点续传。\n")
    write_file(f"{cproj}/sub/nested.md", "# Nested memory\nSubfolder discovery token xylophone.\n")
    write_file(f"{cproj}/.omc/state/hidden.md", "hidden stripe secret should never match\n")
    write_file(f"{cproj}/noise.json", '{"stripe": true}\n')
    write_file(os.path.join(home, ".claude", "projects", home_enc, "memory", "root.md"),
               "# Home memo\nHome-level fallback label check.\n")
    write_file(os.path.join(home, ".claude", "projects", f"{home_enc}-Desktop-alpha-beta-gamma-delta-epsilon", "memory", "seg.md"),
               "# Segment trim\nChecks segment-boundary label trimming.\n")

    # 2. Codex memories + memories_v2: large MEMORY.md (fences + H1>H2), rollout preamble, ad_hoc notes, noise exclusions
    xmem = os.path.join(home, ".codex", "memories")
    xmem2 = os.path.join(home, ".codex", "memories_v2")
    write_file(f"{xmem}/memory_summary.md", "# Summary\nGlobal summary mentions webhook_queue_v1.\n")
    write_file(f"{xmem2}/memory_summary.md", "# Summary V2\nSecond memory store mentions webhook_queue_v2.\n")
    write_file(f"{xmem}/rollout_summaries/2026-12-15-pay.md",
               "thread_id: t-1\nupdated_at: 2026-12-15T09:00:00Z\ncwd: /work/billing-svc\n\n"
               "# Billing Rollout\nAdded idempotency ledger for invoices.\n")
    write_file(f"{xmem}/extensions/ad_hoc/notes/note1.md", "Note: remember canary rollback checklist.\n")
    write_file(f"{xmem}/automations/weekly/memory.md", "# Weekly\nAutomated digest check.\n")
    write_file(f"{xmem}/raw_memories.md", "rawdump_excluded_token should never appear.\n")
    write_file(f"{xmem}/extensions/ext1/resources/doc.md", "ext_resource_excluded_token should never appear.\n")
    write_file(f"{xmem}/skills/demo/SKILL.md", "codex_skill_excluded_token should never appear.\n")
    write_file(f"{xmem}/.git/info.md", "git_hidden_excluded_token should never appear.\n")

    # Build >16 KB Codex MEMORY.md with fenced `# comments` and exact line-number check
    filler = "Filler context paragraph line for size threshold testing.\n" * 320  # >18 KB
    big_mem = (
        "# AlphaProj\n"
        "```bash\n"
        "# fake bash heading inside fence\n"
        "## fake h2 inside fence\n"
        "echo retry_budget_fence\n"
        "```\n"
        + filler +
        "## Retry Budget\n"
        "Cap retry_budget_token at 3 exponential attempts.\n\n"
        "# BetaProj\n"
        "## Queue\n"
        "Use dead-letter queue for poison messages.\n"
    )
    big_path = f"{xmem}/MEMORY.md"
    write_file(big_path, big_mem)
    big_lines = big_mem.splitlines()
    expected_h2_line = big_lines.index("## Retry Budget") + 1
    expected_h2_end = expected_h2_line + 1

    # P1: list-typed frontmatter fields must never crash search
    write_file(f"{cproj}/list-fm.md",
               "---\ntitle: [AlphaListTitle, BetaListTitle]\ndescription: [FirstDesc, SecondDesc]\n"
               "type: [project, ref]\ncwd: [/work/foo]\n---\nList frontmatter body.\n")

    # Zero-config cold-start search BEFORE `kb.py init` (also verifies ~-shortened paths)
    r = run("search", "stripe", env=env)
    assert r.returncode == 0, r.stderr
    assert "no entries match" in r.stdout and "--- local memories" in r.stdout, r.stdout
    assert "[claude:work-payments-api] ~/.claude/projects/" in r.stdout and "(+zh)" in r.stdout, r.stdout
    assert home not in r.stdout, r.stdout  # shortened ~ paths in output
    assert "Stripe C# & #123 retry — Handle #42 duplicate webhook events" in r.stdout, r.stdout
    assert "(project, 2026-12-10)" in r.stdout, r.stdout
    assert "MEMORY.md" not in r.stdout and ".omc" not in r.stdout and "noise.json" not in r.stdout, r.stdout

    # List-typed frontmatter does not crash and stays searchable
    r = run("search", "AlphaListTitle", "--memory-only", env=env)
    assert r.returncode == 0 and "AlphaListTitle, BetaListTitle — FirstDesc, SecondDesc" in r.stdout, r.stdout

    # CJK bilingual dedup prefers .zh.md with (+en), and standalone .zh.md without frontmatter works
    r = run("search", "支付", "回调", "--memory-only", env=env)
    assert r.returncode == 0 and "stripe.zh.md" in r.stdout and "(+en)" in r.stdout, r.stdout
    r = run("search", "断点续传", "--memory-only", env=env)
    assert r.returncode == 0 and "no-fm.zh.md" in r.stdout and "断点续传笔记" in r.stdout and "(+en)" not in r.stdout, r.stdout

    # Recursive Claude walk + home & segment-trimmed project labels
    assert "sub/nested.md" in run("search", "xylophone", "--source", "claude", env=env).stdout
    assert "[claude:home]" in run("search", "fallback", "--source", "claude", env=env).stdout
    seg_out = run("search", "segment-boundary", "--source", "claude", env=env).stdout
    assert "[claude:beta-gamma-delta-epsilon]" in seg_out, seg_out

    # Codex: H1>H2 chunking with exact raw 1-based line range, ~-shortened path, & fence immunity
    r = run("search", "AlphaProj", "retry_budget_token", "--source", "codex", env=env)
    assert r.returncode == 0, r.stderr
    assert f"~/.codex/memories/MEMORY.md  [L{expected_h2_line}-{expected_h2_end}]" in r.stdout, r.stdout
    assert "AlphaProj > Retry Budget" in r.stdout, r.stdout
    assert "fake bash heading" not in r.stdout and "fake h2 inside fence" not in r.stdout, r.stdout

    # Codex: rollout preamble (cwd + ISO date), guarded Note: prose, memories_v2, noise exclusions
    r = run("search", "billing-svc", "ledger", "--source", "codex", env=env)
    assert r.returncode == 0 and "2026-12-15-pay.md" in r.stdout and "(2026-12-15)" in r.stdout, r.stdout
    assert "Note: remember canary rollback checklist." in run("search", "canary", "--source", "codex", env=env).stdout
    assert "[codex:v2]" in run("search", "webhook_queue_v2", "--source", "codex", env=env).stdout
    for tok in ("rawdump_excluded_token", "ext_resource_excluded_token", "codex_skill_excluded_token", "git_hidden_excluded_token"):
        assert "no memories match" in run("search", tok, "--memory-only", env=env).stdout

    # `kb.py init` reports auto-discovered sources without creating sources.json / context.md
    r = run("init", env=env)
    assert r.returncode == 0 and "Local memories auto-discovered: claude" in r.stdout and "codex" in r.stdout, r.stdout
    assert not os.path.exists(f"{kb_root}/sources.json") and not os.path.exists(f"{kb_root}/context.md")

    # Combined KB + memory search keeps KB on line 0; --kb-only hides memories
    page2 = os.path.join(d, "p2.html")
    write_file(page2, "<html><body>stripe filler " + "word " * 100 + "</body></html>")
    write_file(f"{kb_root}/topics/stripe-kb.md",
               ENTRY.format(review_by="2027-06-01", page="file://" + page2, cite="").replace("Resumable file uploads", "Stripe webhooks"))
    r = run("search", "stripe", env=env)
    assert r.stdout.splitlines()[0].split()[1] == "topics/stripe-kb.md", r.stdout
    assert "--- local memories" in r.stdout, r.stdout
    kb_only = run("search", "stripe", "--kb-only", env=env).stdout
    assert "topics/stripe-kb.md" in kb_only and "--- local memories" not in kb_only, kb_only
    assert run("search", "stripe", "--memory-only", "--limit", "1", env=env).stdout.count("\n     ") == 1

    # `kb.py sources` summary, list (~-shortened paths), add (dir + single .md), disable/enable, remove
    r = run("sources", env=env)
    assert r.returncode == 0 and "claude" in r.stdout and "codex" in r.stdout and "windsurf" in r.stdout, r.stdout
    r = run("sources", "list", "--limit", "2", env=env)
    assert r.returncode == 0 and "more (use --limit 0" in r.stdout and home not in r.stdout, r.stdout
    r = run("sources", "list", "claude", "--limit", "0", env=env)
    assert r.returncode == 0 and "MEMORY.md" not in r.stdout and "~/.claude/projects/" in r.stdout and "stripe.md" in r.stdout, r.stdout

    docs_dir = os.path.join(home, "my-docs")
    outside_dir = os.path.join(home, "outside-secret")
    write_file(f"{outside_dir}/leaked.md", "# Secret\nescaped_symlink_secret\n")
    write_file(f"{outside_dir}/creds.env", "API_KEY=secret\n")
    write_file(f"{docs_dir}/arch.md", "---\ntitle: Payments Architecture\ntags:\n  - arch\n  - idempotency\n---\nUse outbox pattern.\n")
    # P2: user-mounted MEMORY.md (even with links + prose) must NEVER be filtered
    write_file(f"{docs_dir}/MEMORY.md", "# Notes\n- [Arch](arch.md) — link line\nCustom mounted memory prose custom_mem_md_token.\n")
    # P2: >16 KB file with frontmatter title & description not repeated in chunk body
    write_file(f"{docs_dir}/big-guide.md",
               "---\ntitle: UniqueDocTitleXYZ\ndescription: UniqueDocDescXYZ\n---\n"
               "# Section One\n" + filler + "\n## Section Two\nDetail about distributed locks.\n")
    write_file(f"{docs_dir}/node_modules/skip.md", "idempotency should be skipped in node_modules\n")
    with open(f"{docs_dir}/bad-utf8.md", "wb") as f:
        f.write(b"# Binaryish\n\xff\xfe idempotency_utf8_safe\n")
    write_file(f"{docs_dir}/huge.md", "idempotency_huge_skip " * 110_000)  # >2 MB
    os.symlink(os.path.join(docs_dir, "missing-target.md"), os.path.join(docs_dir, "broken.md"))
    os.symlink(os.path.join(outside_dir, "leaked.md"), os.path.join(docs_dir, "escape.md"))
    os.symlink(os.path.join(outside_dir, "leaked.md"), os.path.join(xmem, "rollout_summaries", "escape.md"))

    r = run("sources", "add", "docs", docs_dir, env=env)
    assert r.returncode == 0 and "~/my-docs" in r.stdout, r.stdout
    raw_cfg = open(f"{kb_root}/sources.json", encoding="utf-8").read()
    assert "~/my-docs" in raw_cfg and home not in raw_cfg, raw_cfg  # privacy: $HOME contracted to ~
    r = run("search", "idempotency", "--source", "docs", env=env)
    assert r.returncode == 0 and "~/my-docs/arch.md" in r.stdout and "node_modules" not in r.stdout and "huge.md" not in r.stdout, r.stdout
    assert "~/my-docs/bad-utf8.md" in run("search", "idempotency_utf8_safe", "--source", "docs", env=env).stdout

    # P2: >16 KB chunked file still matches frontmatter title & description
    r = run("search", "UniqueDocTitleXYZ", "--source", "docs", env=env)
    assert r.returncode == 0 and "~/my-docs/big-guide.md" in r.stdout and "[L" in r.stdout, r.stdout
    r = run("search", "UniqueDocDescXYZ", "locks", "--source", "docs", env=env)
    assert r.returncode == 0 and "Section One > Section Two" in r.stdout, r.stdout
    # P2: custom-mounted MEMORY.md with link + prose is NOT filtered
    r = run("search", "custom_mem_md_token", "--source", "docs", env=env)
    assert r.returncode == 0 and "~/my-docs/MEMORY.md" in r.stdout, r.stdout

    # P2: quoted-phrase search preserves exact phrase in both KB and memories
    for slug, title, body_word in (
        ("only-retry", "Only retry topic", "retry logic only"),
        ("only-budget", "Only budget topic", "budget limits only"),
        ("exact-phrase", "Exact phrase topic", "set a strict retry budget per service"),
    ):
        write_file(f"{kb_root}/topics/{slug}.md",
                   ENTRY.format(review_by="2027-06-01", page="file://" + page2, cite="")
                   .replace("Resumable file uploads", title)
                   .replace("Use the tus protocol [E1] or S3 multipart uploads [E2].", body_word))
    write_file(f"{docs_dir}/phrase-split.md", "# Split words\nSet retry count separately from budget cap.\n")
    write_file(f"{docs_dir}/phrase-exact.md", "# Exact words\nConfigure a retry budget for upstream calls.\n")
    r = run("search", "retry budget", "--kb-only", env=env)
    assert r.returncode == 0 and "topics/exact-phrase.md" in r.stdout, r.stdout
    assert "only-retry.md" not in r.stdout and "only-budget.md" not in r.stdout, r.stdout
    r = run("search", "retry budget", "--kb-only", "--limit", "1", env=env)
    assert r.returncode == 0 and "topics/exact-phrase.md" in r.stdout and "tip:" not in r.stdout, r.stdout
    r = run("search", "retry budget", "--source", "docs", env=env)
    assert r.returncode == 0 and "phrase-exact.md" in r.stdout and "phrase-split.md" not in r.stdout, r.stdout

    # Zero-hit quoted multi-word tip (printed only on 0-hit queries containing whitespace)
    for extra in ((), ("--kb-only",), ("--memory-only",)):
        rt = run("search", "hugo fuse search", *extra, env=env)
        assert rt.returncode == 0 and "tip: pass multiple words as separate arguments" in rt.stdout, (extra, rt.stdout)
    assert "tip:" not in run("search", "nonexistent_single_token", env=env).stdout

    # Oversized (>100 lines) ## section sub-splits on ###/#### with exact 1-based lines & fence safety
    long_summary = (
        "# Memory Summary\n\n"
        "## What's in Memory\n"
        "Overview intro line.\n\n"
        "#### 2026-12-10 Earlier Entry\n"
        "```bash\n"
        "#### fake fenced subheading\n"
        "echo subsplit_fence_line\n"
        "```\n"
        + filler +
        "\n#### 2026-12-14 Oracle Note\n"
        "Use subsplit_oracle_token with SHA-256 verification.\n\n"
        "#### 2026-12-15 Later Entry\n"
        "Another short summary note.\n"
    )
    write_file(f"{docs_dir}/long-summary.md", long_summary)
    ls_lines = long_summary.splitlines()
    exp_sub_start = ls_lines.index("#### 2026-12-14 Oracle Note") + 1
    exp_sub_end = exp_sub_start + 1
    rs = run("search", "subsplit_oracle_token", "--source", "docs", env=env)
    assert rs.returncode == 0, rs.stderr
    assert f"~/my-docs/long-summary.md  [L{exp_sub_start}-{exp_sub_end}]" in rs.stdout, rs.stdout
    assert "Memory Summary > What's in Memory > 2026-12-14 Oracle Note" in rs.stdout, rs.stdout
    assert "fake fenced subheading" not in run("search", "subsplit_fence_line", "--source", "docs", env=env).stdout

    # P2: symlink escaping mounted dir or Codex dir is never read; non-.md single file rejected
    assert "no memories match" in run("search", "escaped_symlink_secret", "--source", "docs", env=env).stdout
    assert "no memories match" in run("search", "escaped_symlink_secret", "--source", "codex", env=env).stdout
    assert run("sources", "add", "badenv", f"{outside_dir}/creds.env", env=env).returncode == 1
    bad_md_link = os.path.join(home, "trick.md")
    os.symlink(f"{outside_dir}/creds.env", bad_md_link)
    assert run("sources", "add", "badlink", bad_md_link, env=env).returncode == 1

    single_note = os.path.join(home, "notes.md")
    write_file(single_note, "# Single Note\nCustom single_file_token.\n")
    assert run("sources", "add", "notes", single_note, env=env).returncode == 0
    assert "~/notes.md" in run("search", "single_file_token", "--source", "notes", env=env).stdout

    assert run("sources", "disable", "codex", env=env).returncode == 0
    assert "disabled" in run("sources", env=env).stdout
    assert run("search", "canary", "--source", "codex", env=env).returncode == 1
    assert "no memories match" in run("search", "canary", "--memory-only", env=env).stdout
    assert run("sources", "enable", "codex", env=env).returncode == 0
    assert "note1.md" in run("search", "canary", "--source", "codex", env=env).stdout
    assert run("sources", "remove", "docs", env=env).returncode == 0
    assert run("sources", "remove", "docs", env=env).returncode == 1

    # Strict CLI validation
    assert run("search", "stripe", "--kb-only", "--source", "claude", env=env).returncode == 2
    assert run("search", "stripe", "--kb-only", "--memory-only", env=env).returncode == 2
    assert run("search", "   ", env=env).returncode == 2
    assert run("search", "stripe", "--limit", "0", env=env).returncode == 2
    assert run("search", "stripe", "--source", "nope", env=env).returncode == 1
    assert run("sources", "list", "--limit", "-1", env=env).returncode == 2
    assert run("sources", "add", "BadName", single_note, env=env).returncode == 1
    assert run("sources", "add", "claude", single_note, env=env).returncode == 1
    assert run("sources", "add", "kb", single_note, env=env).returncode == 1
    assert run("sources", "add", "missing", os.path.join(d, "does-not-exist"), env=env).returncode == 1
    assert run("sources", "add", "emptypath", "", env=env).returncode == 1
    assert run("sources", "add", "spacepath", "   ", env=env).returncode == 1
    assert run("sources", "disable", "nope", env=env).returncode == 1
    assert run("sources", "enable", "nope", env=env).returncode == 1

    # P2: empty/whitespace path in sources.json is ignored with warning and NEVER mounts CWD
    write_file(f"{kb_root}/sources.json", json.dumps({
        "disabled": [],
        "sources": [{"name": "empty", "path": ""}, {"name": "spaces", "path": "   "}, {"name": "notes", "path": "~/notes.md"}],
    }))
    r = run("sources", env=env)
    assert r.returncode == 0 and "warning:" in r.stderr and "empty" not in r.stdout and "spaces" not in r.stdout and "notes" in r.stdout, (r.stdout, r.stderr)

    # P1: corrupt sources.json fails CLOSED (all built-ins disabled, KB search works) and refuses overwrite
    corrupt_raw = "{corrupt json"
    write_file(f"{kb_root}/sources.json", corrupt_raw)
    r = run("search", "stripe", "--memory-only", env=env)
    assert r.returncode == 0 and "warning:" in r.stderr and "no memories match" in r.stdout, (r.stdout, r.stderr)
    r = run("search", "stripe", env=env)
    assert r.returncode == 0 and "topics/stripe-kb.md" in r.stdout and "--- local memories" not in r.stdout, r.stdout
    for cmd_args in (
        ("sources", "add", "extra", single_note),
        ("sources", "remove", "notes"),
        ("sources", "disable", "claude"),
        ("sources", "enable", "claude"),
    ):
        rw = run(*cmd_args, env=env)
        assert rw.returncode == 1 and "refusing to overwrite corrupt" in rw.stderr, (cmd_args, rw.stderr)
    assert open(f"{kb_root}/sources.json", encoding="utf-8").read() == corrupt_raw

    # P2 unit checks on _memory.py: early source filtering + newest-first cap (walk_md & iter_codex_files)
    mem_path = os.path.join(os.path.dirname(KB), "_memory.py")
    spec = importlib.util.spec_from_file_location("_memory_test", mem_path)
    _m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(_m)

    # Verify select_sources(name="codex") never walks ~/.claude (with full env isolation)
    os.remove(f"{kb_root}/sources.json")
    saved_env = {k: os.environ.get(k) for k in ("HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME")}
    old_walk = os.walk
    walked = []
    def spy_walk(top, *args, **kwargs):
        walked.append(top)
        return old_walk(top, *args, **kwargs)
    try:
        os.environ["HOME"] = home
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
        os.environ.pop("CODEX_HOME", None)
        os.walk = spy_walk
        sel, err = _m.select_sources(kb_root, name="codex")
        assert not err and len(sel) == 1 and sel[0]["name"] == "codex", (sel, err)
        assert not any(".claude" in p for p in walked), walked
    finally:
        os.walk = old_walk
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # Verify walk_md cap keeps newest mtime files, not alphabetically earliest
    cap_dir = os.path.join(d, "cap-walk")
    for idx, (fname, ts) in enumerate((("aaa.md", 100), ("bbb.md", 200), ("ccc.md", 300), ("zzz.md", 400))):
        fp = os.path.join(cap_dir, fname)
        write_file(fp, f"# File {idx}\n")
        os.utime(fp, (ts, ts))
    kept, capped = _m.walk_md(cap_dir, cap=2)
    assert capped and [os.path.basename(p) for p in kept] == ["zzz.md", "ccc.md"], (kept, capped)

    # Verify iter_codex_files cap prioritizes distilled (v2 + v1) first, then newest rollouts across both
    cap_codex = os.path.join(d, "cap-codex")
    for rel, ts in (
        ("memories/memory_summary.md", 10),
        ("memories_v2/memory_summary.md", 20),
        ("memories/rollout_summaries/old1.md", 100),
        ("memories/rollout_summaries/old2.md", 150),
        ("memories_v2/rollout_summaries/new_v2.md", 500),
        ("memories/rollout_summaries/new_v1.md", 400),
    ):
        fp = os.path.join(cap_codex, rel)
        write_file(fp, "# x\n")
        os.utime(fp, (ts, ts))
    ck, cc = _m.iter_codex_files(cap_codex, cap=4)
    rel_kept = [os.path.relpath(p, cap_codex) for _, p in ck]
    assert cc and set(rel_kept) == {
        "memories_v2/memory_summary.md", "memories/memory_summary.md",
        "memories_v2/rollout_summaries/new_v2.md", "memories/rollout_summaries/new_v1.md",
    }, (rel_kept, cc)

print("kb.py self-check ok")
