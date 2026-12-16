#!/usr/bin/env python3
"""research-for-me knowledge base helper. Python 3 stdlib only.

The knowledge base (KB) lives in $RESEARCH_KB, or ~/research-kb if that is not set.

  kb.py init                 create the folder layout and report discovered local memories (safe to run again)
  kb.py search WORD [WORD..] [--kb-only | --memory-only] [--source NAME] [--limit N]
                             search verified KB entries and discovered local agent memories; best match first
  kb.py sources              show auto-discovered agent memory sources and custom mounted sources
  kb.py sources list [NAME] [--limit N]
                             list discovered local memory files (titles, dates, paths)
  kb.py sources add NAME PATH | remove NAME | disable NAME | enable NAME
                             mount/remove custom folders or .md files, or toggle built-in sources
  kb.py index                rewrite INDEX.md, the table of contents for people
  kb.py stale                list entries that need a refresh
  kb.py find URL WORD [WORD..]
                             print the exact sentences on a page that contain the words (to copy as a Quote)
  kb.py check FILE [--offline] [--evidence-only]
                             check one entry: required fields, evidence format, [E#] references,
                             and (online) that each source opens and contains its quote;
                             --evidence-only checks a gatherer's file of evidence blocks
"""
import argparse, html, importlib.util, os, re, sys, urllib.request
from datetime import date

STATUSES = ("draft", "used", "trusted", "stale", "retired")
EVIDENCE_TYPES = ("fact", "code", "user report", "vendor claim", "estimate")
REQUIRED = ("title", "question", "status", "created", "verified_at", "review_by")
SECTIONS = ("## Answer", "## Approaches", "## Evidence", "## Unknown")
UA = "research-for-me-kb-check/0.1"


def _load_memory_module():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_memory.py")
    spec = importlib.util.spec_from_file_location("_memory", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_mem = _load_memory_module()


def kb_dir():
    return os.path.expanduser(os.environ.get("RESEARCH_KB") or "~/research-kb")


def parse(path):
    """Return (frontmatter dict, body). Frontmatter is flat `key: value` or `key: [a, b]`."""
    text = open(path, encoding="utf-8").read()
    fm, body = {}, text
    if text.startswith("---\n") and (end := text.find("\n---", 4)) > 0:
        for line in text[4:end].splitlines():
            if ":" in line and not line.startswith((" ", "-", "#")):
                k, v = line.split(":", 1)
                v = re.sub(r"\s+#.*$", "", v).strip()
                if v.startswith("[") and v.endswith("]"):
                    v = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
                else:
                    v = v.strip("'\"")
                fm[k.strip()] = v
        body = text[end + 4:]
    return fm, body


def to_date(s):
    try:
        return date.fromisoformat(str(s))
    except ValueError:
        return None


def entries():
    root = os.path.join(kb_dir(), "topics")
    for dirpath, _, files in os.walk(root):
        for f in sorted(files):
            if f.endswith(".md"):
                p = os.path.join(dirpath, f)
                yield p, *parse(p)


def needs_review(fm, today=None):
    rb = to_date(fm.get("review_by", ""))
    if fm.get("status") == "stale":
        return "marked stale"
    if rb and rb < (today or date.today()):
        return f"review_by {rb} passed"
    return ""


def cmd_init(a):
    root = kb_dir()
    os.makedirs(os.path.join(root, "topics"), exist_ok=True)
    os.makedirs(os.path.join(root, "runs"), exist_ok=True)
    files = {
        "README.md": "# Research knowledge base\n\nWritten by the research-for-me skill; meant to be read by people too.\n"
                     "Start at INDEX.md. One topic per file in topics/. Raw research of each run is in runs/.\n"
                     "Every entry keeps its sources, the date it was checked (verified_at) and when to check it again (review_by).\n",
        "method-notes.md": "# Method notes\n\nHow research went: what found the key evidence, what was missed, which queries worked.\n"
                           "Read before planning a run. A note seen twice moves to Rules. Keep this file under ~60 lines.\n\n"
                           "## Rules\n\n## Recent notes\n",
    }
    for name, text in files.items():
        p = os.path.join(root, name)
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8").write(text)
    cmd_index(a)
    print(f"KB ready at {root}")
    active = [f"{s['name']} ({len(s['files'])})" for s in _mem.discover_sources(root)
              if s["builtin"] and s["status"] == "active"]
    if active:
        print(f"Local memories auto-discovered: {', '.join(active)}")
    else:
        print("No local agent memories auto-discovered yet.")
    print("Mount extra folders anytime: kb.py sources add <name> <path>")


def score(words, fm, body):
    head = " ".join([fm.get("title", ""), fm.get("question", "")] + list(fm.get("tags", []) or [])
                    + list(fm.get("stack", []) or [])).lower()
    low = body.lower()
    return sum((3 if w in head else 0) + min(low.count(w), 3) for w in words)


def cmd_search(a):
    words = [arg.strip().lower() for arg in a.words if arg.strip()]
    if not words:
        print("error: search query must contain at least one non-whitespace word", file=sys.stderr)
        return 2
    if a.limit is not None and a.limit <= 0:
        print("error: --limit must be >= 1", file=sys.stderr)
        return 2
    if a.source and a.kb_only:
        print("error: --source cannot be used with --kb-only", file=sys.stderr)
        return 2

    root = kb_dir()
    kb_limit = a.limit if a.limit is not None else 10
    mem_limit = a.limit if a.limit is not None else 8
    search_kb = not a.memory_only and not a.source
    search_mem = not a.kb_only

    mem_sources = []
    if search_mem:
        mem_sources, err = _mem.select_sources(root, name=a.source)
        if err:
            print(err, file=sys.stderr)
            return 1

    kb_hits = []
    if search_kb:
        kb_hits = sorted(((score(words, fm, body), p, fm) for p, fm, body in entries()), key=lambda x: -x[0])
        kb_hits = [h for h in kb_hits if h[0] > 0][:kb_limit]

    mem_hits = _mem.search_memories(words, mem_sources, limit=mem_limit) if search_mem else []

    def maybe_phrase_tip():
        if any(any(ch.isspace() for ch in w) for w in words):
            print("tip: pass multiple words as separate arguments (e.g. kb.py search word1 word2), not one quoted phrase")

    if search_kb:
        if not kb_hits and not mem_hits:
            print("no entries match: try other words or synonyms (also in other languages)")
            maybe_phrase_tip()
            return 0
        if not kb_hits:
            print("no entries match in KB")
        for s, p, fm in kb_hits:
            flag = needs_review(fm)
            print(f"{s:>3}  {os.path.relpath(p, root)}  [{fm.get('status', '?')}] checked {fm.get('verified_at', '?')}"
                  f"  review_by {fm.get('review_by', '?')}{'  NEEDS REVIEW: ' + flag if flag else ''}\n     {fm.get('title', '')}")

    if search_mem:
        if not mem_hits:
            if not search_kb:
                print("no memories match: try other words or synonyms (also in other languages)")
                maybe_phrase_tip()
            return 0
        if search_kb:
            print()
        print("--- local memories (unverified context; do not leak private details to web searches) ---")
        for h in mem_hits:
            meta = ", ".join(x for x in (h["type"], h["date"]) if x)
            parts = [f"{h['score']:>3}  [{h['label']}] {_mem.contract_home(h['path'])}"]
            if h["lines"]:
                parts.append(h["lines"])
            if meta:
                parts.append(f"({meta})")
            if h["sibling"]:
                parts.append(h["sibling"])
            print("  ".join(parts))
            line2 = h["title"]
            if h["snippet"] and h["snippet"] != h["title"]:
                line2 = f"{line2} — {h['snippet']}"
            print(f"     {line2}")
    return 0


def cmd_sources(a):
    root = kb_dir()
    cfg = _mem.load_sources_config(root)
    sub = a.src_cmd

    if sub is None:
        all_sources = _mem.discover_sources(root, cfg=cfg)
        print(f"Sources (auto-discovered + {_mem.contract_home(_mem.sources_path(root))}):")
        for s in all_sources:
            print(f"  {s['name']:<14} {s['status']:<9} {len(s['files']):>4} files   {s['path_desc']}")
        return 0

    if sub == "list":
        if a.limit < 0:
            print("error: --limit must be >= 0", file=sys.stderr)
            return 2
        selected, err = _mem.select_sources(root, cfg=cfg, name=a.name)
        if err:
            print(err, file=sys.stderr)
            return 1
        rows = []
        for s in selected:
            for label, path in s["files"]:
                mem = _mem.parse_memory(path)
                if mem:
                    rows.append((mem["date"], label, path, mem["type"], mem["title"]))
        rows.sort(key=lambda r: (r[2],))
        rows.sort(key=lambda r: r[0], reverse=True)
        if not rows:
            print(f"no memory files in '{a.name}'" if a.name else "no memory files found")
            return 0
        shown = rows if a.limit == 0 else rows[:a.limit]
        for mdate, label, path, mtype, title in shown:
            meta = ", ".join(x for x in (mtype, mdate) if x)
            print(f"[{label}] {_mem.contract_home(path)}  ({meta})\n     {title}")
        if a.limit and len(rows) > a.limit:
            print(f"... {len(rows) - a.limit} more (use --limit 0 to show all)")
        return 0

    if cfg["corrupt"]:
        print(f"error: refusing to overwrite corrupt {_mem.sources_path(root)} — fix or remove it first", file=sys.stderr)
        return 1

    if sub == "add":
        name = a.name
        if not _mem.SOURCE_NAME_RE.match(name):
            print("error: source name must match ^[a-z0-9][a-z0-9_-]*$", file=sys.stderr)
            return 1
        if name in _mem.BUILTIN_SOURCES or name == "kb":
            print(f"error: '{name}' is a reserved source name", file=sys.stderr)
            return 1
        if any(s["name"] == name for s in cfg["sources"]):
            print(f"error: source '{name}' already exists (remove it first)", file=sys.stderr)
            return 1
        if not a.path.strip():
            print("error: path cannot be empty", file=sys.stderr)
            return 1
        ab = os.path.abspath(os.path.expanduser(a.path))
        if not os.path.exists(ab):
            print(f"error: path does not exist: {ab}", file=sys.stderr)
            return 1
        if os.path.isfile(ab):
            if not ab.lower().endswith(".md") or not os.path.realpath(ab).lower().endswith(".md"):
                print(f"error: single-file source must be a .md file: {ab}", file=sys.stderr)
                return 1
        elif not os.path.isdir(ab):
            print(f"error: source path must be a directory or .md file: {ab}", file=sys.stderr)
            return 1
        stored = _mem.contract_home(ab)
        cfg["sources"].append({"name": name, "path": stored})
        _mem.save_sources_config(root, cfg)
        print(f"added source '{name}' -> {stored}")
        return 0

    if sub == "remove":
        kept = [s for s in cfg["sources"] if s["name"] != a.name]
        if len(kept) == len(cfg["sources"]):
            print(f"error: custom source '{a.name}' not found", file=sys.stderr)
            return 1
        cfg["sources"] = kept
        _mem.save_sources_config(root, cfg)
        print(f"removed source '{a.name}'")
        return 0

    if sub in ("disable", "enable"):
        if a.name not in _mem.BUILTIN_SOURCES:
            print(f"error: '{a.name}' is not a built-in source (valid: {', '.join(_mem.BUILTIN_SOURCES)})", file=sys.stderr)
            return 1
        if sub == "disable":
            if a.name not in cfg["disabled"]:
                cfg["disabled"].append(a.name)
                _mem.save_sources_config(root, cfg)
            print(f"disabled built-in source '{a.name}'")
        else:
            if a.name in cfg["disabled"]:
                cfg["disabled"] = [x for x in cfg["disabled"] if x != a.name]
                _mem.save_sources_config(root, cfg)
            print(f"enabled built-in source '{a.name}'")
        return 0

    return 0


def cmd_index(a):
    rows, due = [], 0
    for p, fm, _ in sorted(entries(), key=lambda e: e[1].get("title", "").lower()):
        flag = needs_review(fm)
        due += bool(flag)
        tags = ", ".join(fm.get("tags", []) or [])
        rows.append(f"| [{fm.get('title', os.path.basename(p))}]({os.path.relpath(p, kb_dir())}) | {fm.get('status', '')} "
                    f"| {fm.get('verified_at', '')} | {fm.get('review_by', '')}{' ⚠' if flag else ''} | {tags} |")
    text = (f"# Research knowledge base\n\nUpdated {date.today()} by `kb.py index`. {len(rows)} entries, {due} need review (⚠).\n\n"
            "| Topic | Status | Checked | Review by | Tags |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    os.makedirs(kb_dir(), exist_ok=True)
    open(os.path.join(kb_dir(), "INDEX.md"), "w", encoding="utf-8").write(text)
    print(f"INDEX.md: {len(rows)} entries, {due} need review")


def cmd_stale(a):
    n = 0
    for p, fm, _ in entries():
        if fm.get("status") != "retired" and (flag := needs_review(fm)):
            n += 1
            print(f"{os.path.relpath(p, kb_dir())}: {flag}  ({fm.get('title', '')})")
    print(f"{n} entries need review")


def section(body, name):
    m = re.search(rf"^{re.escape(name)}\b.*?$(.*?)(?=^## |\Z)", body, re.M | re.S)
    return m.group(1) if m else ""


def evidence(body):
    """Parse '### E1 · type · YYYY-MM-DD' blocks with Claim:/Source:/Quote: lines."""
    out = []
    for m in re.finditer(r"^### (E\d+)\s*·\s*([^·\n]+?)\s*·\s*(\S+)\s*$(.*?)(?=^### |\Z)", section(body, "## Evidence"), re.M | re.S):
        fields = dict(re.findall(r"^(Claim|Source|Quote):\s*(.+)$", m.group(4), re.M))
        out.append({"id": m.group(1), "type": m.group(2).strip().lower(), "date": m.group(3),
                    "claim": fields.get("Claim", ""), "url": fields.get("Source", "").strip("<> "),
                    "quote": fields.get("Quote", "").strip().strip('"“”')})
    return out


def norm(s):
    s = html.unescape(s).lower().translate(str.maketrans("“”‘’–— ", "\"\"''-- "))
    return re.sub(r"\s+", " ", s).strip()


def loose(s):  # drop punctuation, keep letters, digits and CJK
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip()


def fetch_text(url):
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/(.+?)(#.*)?$", url)
    if m:  # read the raw file instead of GitHub's page
        url = f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        ctype = r.headers.get("Content-Type", "")
        raw = r.read(4_000_000)
    if ctype and not re.search(r"text|html|json|xml|markdown", ctype):
        return None, ctype
    text = raw.decode("utf-8", "replace")
    if "html" not in ctype and not re.match(r"\s*<(!doctype|html)", text, re.I):
        return text, ctype  # source code or plain text: '<' and '>' are content, not tags
    visible = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", text)
    # some docs sites ship their text only as JSON inside <script>; keep a decoded copy as a fallback
    scripts = " ".join(re.findall(r"(?is)<script\b[^>]*>(.*?)</script>", text))
    scripts = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), scripts).replace("\\n", " ").replace('\\"', '"')
    return re.sub(r"(?s)<[^>]+>", " ", visible) + "\n" + re.sub(r"(?s)<[^>]+>", " ", scripts), ctype


def cmd_find(a):
    """Print exact sentences from a page that contain all the words, ready to paste as a Quote."""
    try:
        text, ctype = fetch_text(a.url)
    except Exception as x:
        print(f"could not open {a.url}: {str(x)[:80]}"); return 1
    if text is None:
        print(f"{ctype} source: open it another way and quote by hand"); return 1
    words = [w.lower() for w in a.words]
    sents = [re.sub(r"\s+", " ", html.unescape(s)).strip() for s in re.split(r"(?<=[.!?。！？])\s+|\n\s*\n", text)]
    sents = [s for s in sents if 20 <= len(s) <= 600]
    # most words first; sentences that are clean prose before JSON fragments from <script>
    ranked = sorted(((sum(w in s.lower() for w in words), s) for s in sents), key=lambda x: (-x[0], '{"' in x[1]))
    best = [s for n, s in ranked if n == len(words)][:5] or [s for n, s in ranked if n][:3]
    if not best:
        print("no sentence contains these words; try other words"); return 1
    for s in best:
        print(f'"{s}"')
    return 0


def cmd_check(a):
    fm, body = parse(a.file)
    errors, warns = [], []
    if a.evidence_only:  # a gatherer's lens file: evidence blocks only, no frontmatter or sections
        body = "## Evidence\n" + re.sub(r"^## ", "#### ", body, flags=re.M)  # gatherers' own '## ' headers must not end the section
    for k in () if a.evidence_only else REQUIRED:
        if not fm.get(k):
            errors.append(f"frontmatter: missing {k}")
    if fm.get("status") and fm["status"] not in STATUSES:
        errors.append(f"frontmatter: status must be one of {', '.join(STATUSES)}")
    for k in ("created", "verified_at", "review_by"):
        if fm.get(k) and not to_date(fm[k]):
            errors.append(f"frontmatter: {k} is not YYYY-MM-DD")
    for s in () if a.evidence_only else SECTIONS:
        if not re.search(rf"^{re.escape(s)}\b", body, re.M):
            errors.append(f"missing section {s}")
    ev = evidence(body)
    ids = {e["id"] for e in ev}
    if not ev:
        errors.append("no evidence blocks (### E1 · type · YYYY-MM-DD)")
    for e in ev:
        if e["type"] not in EVIDENCE_TYPES:
            errors.append(f"{e['id']}: type '{e['type']}' not one of {', '.join(EVIDENCE_TYPES)}")
        if not to_date(e["date"]):
            errors.append(f"{e['id']}: date '{e['date']}' is not YYYY-MM-DD")
        for f in ("claim", "url", "quote"):
            if not e[f]:
                errors.append(f"{e['id']}: missing {f.capitalize()}:")
    outside = body.replace(section(body, "## Evidence"), "")
    used = set(re.findall(r"\[(E\d+)\]", outside))
    for i in sorted(used - ids):
        errors.append(f"[{i}] is cited but has no evidence block")
    for i in sorted(ids - used) if not a.evidence_only else ():
        warns.append(f"{i} is never cited in the text")
    counts = {"opened": 0, "quote found": 0, "quote missing": 0, "not checked": 0}
    if not a.offline:
        for e in ev:
            if not e["url"].startswith(("http://", "https://", "file://")):
                continue
            try:
                text, ctype = fetch_text(e["url"])
            except Exception as x:  # unverifiable is not false: warn, do not fail
                counts["not checked"] += 1
                warns.append(f"{e['id']}: could not open {e['url']} ({str(x)[:60]})")
                continue
            counts["opened"] += 1
            if text is None:
                counts["not checked"] += 1
                warns.append(f"{e['id']}: {ctype} source, check the quote by hand")
            elif len(norm(text)) < 300:
                counts["not checked"] += 1
                warns.append(f"{e['id']}: page has almost no text (needs JavaScript?), check by hand")
            elif norm(e["quote"]) in norm(text) or loose(norm(e["quote"])) in loose(norm(text)):
                counts["quote found"] += 1
            else:
                counts["quote missing"] += 1
                warns.append(f"{e['id']}: quote not found on the page — fix it, find another source, or remove the claim")
    for x in errors:
        print("ERROR  " + x)
    for x in warns:
        print("WARN   " + x)
    net = "offline" if a.offline else ", ".join(f"{k} {v}" for k, v in counts.items())
    print(f"{len(ev)} evidence blocks, {len(used)} cited; {net}; {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init"); sp.add_parser("index"); sp.add_parser("stale")
    s = sp.add_parser("search")
    s.add_argument("words", nargs="+")
    sg = s.add_mutually_exclusive_group()
    sg.add_argument("--kb-only", action="store_true", help="search only verified KB entries in topics/")
    sg.add_argument("--memory-only", action="store_true", help="search only local agent memories and mounted sources")
    s.add_argument("--source", help="filter memory search to one source (implies --memory-only)")
    s.add_argument("--limit", type=int, default=None, help="max results per group")
    src = sp.add_parser("sources")
    src_sp = src.add_subparsers(dest="src_cmd")
    sl = src_sp.add_parser("list"); sl.add_argument("name", nargs="?"); sl.add_argument("--limit", type=int, default=50)
    sa = src_sp.add_parser("add"); sa.add_argument("name"); sa.add_argument("path")
    sr = src_sp.add_parser("remove"); sr.add_argument("name")
    sd = src_sp.add_parser("disable"); sd.add_argument("name")
    se = src_sp.add_parser("enable"); se.add_argument("name")
    c = sp.add_parser("check"); c.add_argument("file"); c.add_argument("--offline", action="store_true")
    c.add_argument("--evidence-only", action="store_true", help="check a file of evidence blocks only (a gatherer's lens file)")
    f = sp.add_parser("find"); f.add_argument("url"); f.add_argument("words", nargs="+")
    a = p.parse_args()
    cmds = {"init": cmd_init, "search": cmd_search, "sources": cmd_sources, "index": cmd_index,
            "stale": cmd_stale, "check": cmd_check, "find": cmd_find}
    sys.exit(cmds[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
