#!/usr/bin/env python3
"""Self-check for kb.py (offline: sources are local file:// pages). Run: python3 test_kb.py"""
import os, subprocess, sys, tempfile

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


with tempfile.TemporaryDirectory() as d:
    env = {**os.environ, "RESEARCH_KB": d}
    page = os.path.join(d, "page.html")
    open(page, "w").write("<html><script>var x=1</script><body><p>tus is an <b>open protocol</b> for resumable\n file uploads."
                          + " filler" * 100 + "</p></body></html>")
    r = run("init", env=env)
    assert r.returncode == 0 and os.path.exists(f"{d}/method-notes.md") and os.path.exists(f"{d}/INDEX.md"), r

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

print("kb.py self-check ok")
