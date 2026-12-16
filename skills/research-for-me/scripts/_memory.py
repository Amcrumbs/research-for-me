"""Cross-agent local memory discovery, parsing, chunking, and search helpers.

Python 3.8+ standard library only. Loaded by kb.py via importlib so it works
even under `python3 -I` (isolated mode).
"""
import glob, json, os, re, sys
from datetime import date, datetime

BUILTIN_SOURCES = ("claude", "codex", "windsurf")
CODEX_PREAMBLE_KEYS = ("thread_id", "updated_at", "rollout_path", "cwd")
SKIP_DIRS = ("node_modules", "__pycache__", "venv", ".venv", "dist", "build", "target")
MAX_FILE_BYTES = 2_000_000
MAX_SOURCE_FILES = 2000
SECTION_SPLIT_BYTES = 16_384
SUBSECTION_SPLIT_LINES = 100
MAX_HITS_PER_FILE = 2
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
MD_LINK_LINE_RE = re.compile(r"^\s*[-*]\s+\[.+?\]\(.+?\.md(?:[#?][^)]*)?\)")
SOURCE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def _to_date(s):
    try:
        return date.fromisoformat(str(s))
    except ValueError:
        return None


def _as_str(val):
    if val is None:
        return ""
    if isinstance(val, list):
        return ", ".join(str(x).strip() for x in val if str(x).strip())
    return str(val)


def sources_path(kb_root):
    return os.path.join(kb_root, "sources.json")


def contract_home(path):
    home = os.path.abspath(os.path.expanduser("~"))
    ab = os.path.abspath(os.path.expanduser(path))
    if ab == home:
        return "~"
    if ab.startswith(home + os.sep):
        return "~" + ab[len(home):]
    return ab


def load_sources_config(kb_root):
    """Load $RESEARCH_KB/sources.json. Fails closed (all built-ins disabled) if corrupt."""
    p = sources_path(kb_root)
    if not os.path.exists(p):
        return {"disabled": [], "sources": [], "corrupt": False}
    try:
        data = json.loads(open(p, encoding="utf-8").read())
        if not isinstance(data, dict):
            raise ValueError("expected JSON object")
        raw_disabled = data.get("disabled", [])
        raw_sources = data.get("sources", [])
        if not isinstance(raw_disabled, list) or not all(isinstance(x, str) for x in raw_disabled):
            raise ValueError("'disabled' must be a list of strings")
        if not isinstance(raw_sources, list) or not all(
            isinstance(x, dict) and isinstance(x.get("name"), str) and isinstance(x.get("path"), str)
            for x in raw_sources
        ):
            raise ValueError("'sources' must be a list of {name, path} objects")
        valid_sources = []
        for x in raw_sources:
            if not x["name"].strip() or not x["path"].strip():
                print(f"warning: ignoring source entry with empty name or path in {p}", file=sys.stderr)
                continue
            valid_sources.append(x)
        return {"disabled": list(raw_disabled), "sources": valid_sources, "corrupt": False}
    except Exception as x:
        print(f"warning: invalid {p} ({x}); disabling local memory sources until fixed", file=sys.stderr)
        return {"disabled": list(BUILTIN_SOURCES), "sources": [], "corrupt": True}


def save_sources_config(kb_root, cfg):
    os.makedirs(kb_root, exist_ok=True)
    payload = {"disabled": cfg["disabled"], "sources": cfg["sources"]}
    open(sources_path(kb_root), "w", encoding="utf-8").write(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def strip_quotes(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    return s


def extract_date(val):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", _as_str(val))
    return m.group(1) if m and _to_date(m.group(1)) else ""


def update_fence(line, fence):
    m = FENCE_RE.match(line)
    if not m:
        return fence
    marker, rest = m.group(1), m.group(2)
    ch, n = marker[0], len(marker)
    if fence is None:
        return None if (ch == "`" and "`" in rest) else (ch, n)
    return None if (ch == fence[0] and n >= fence[1] and not rest.strip()) else fence


def is_link_index(body_lines):
    non_heading = [l for l in body_lines if l.strip() and not l.lstrip().startswith("#")]
    if not non_heading:
        return False
    links = sum(1 for l in non_heading if MD_LINK_LINE_RE.match(l))
    return links >= 1 and links == len(non_heading)


def claude_project_label(dir_name):
    home_enc = re.sub(r"[^A-Za-z0-9-]", "-", os.path.abspath(os.path.expanduser("~")))
    rest = dir_name[len(home_enc):] if dir_name.startswith(home_enc) else dir_name
    segs = [s for s in re.split(r"-+", rest) if s]
    if not segs:
        return "home"
    chosen = [segs[-1]]
    total = len(chosen[0])
    for seg in reversed(segs[:-1]):
        if total + 1 + len(seg) > 24:
            break
        chosen.append(seg)
        total += 1 + len(seg)
    label = "-".join(reversed(chosen))
    return label[:24] if len(label) > 24 else label


def _within_root(path, real_root):
    try:
        rp = os.path.realpath(path)
    except OSError:
        return False
    return rp == real_root or rp.startswith(real_root + os.sep)


def _valid_md_file(path, real_root=None):
    """Return os.stat_result if path is a valid <=2MB .md file inside real_root, else None."""
    try:
        if not os.path.isfile(path):
            return None
        rp = os.path.realpath(path)
        if not path.lower().endswith(".md") or not rp.lower().endswith(".md"):
            return None
        if real_root is not None and not (rp == real_root or rp.startswith(real_root + os.sep)):
            return None
        st = os.stat(path)
        return st if st.st_size <= MAX_FILE_BYTES else None
    except OSError:
        return None


def walk_md(root, skip_dirs=(), cap=MAX_SOURCE_FILES):
    """Recursively collect .md files inside root (no symlink escape), newest first up to cap."""
    real_root = os.path.realpath(root)
    items = []
    for dirpath, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in skip_dirs)
        for f in files:
            if f.startswith(".") or not f.lower().endswith(".md"):
                continue
            p = os.path.join(dirpath, f)
            st = _valid_md_file(p, real_root)
            if st is not None:
                items.append((st.st_mtime, p))
    items.sort(key=lambda x: (x[0], x[1]), reverse=True)
    capped = len(items) > cap
    return [p for _, p in items[:cap]], capped


def iter_codex_files(base, cap=MAX_SOURCE_FILES):
    """Collect Codex memories: distilled files (v2+v1) first, then newest rollout_summaries."""
    distilled, rollouts = [], []
    for sub, label in (("memories_v2", "codex:v2"), ("memories", "codex")):
        root = os.path.join(base, sub)
        if not os.path.isdir(root):
            continue
        real_root = os.path.realpath(root)
        for name in ("memory_summary.md", "MEMORY.md"):
            p = os.path.join(root, name)
            if _valid_md_file(p, real_root) is not None:
                distilled.append((label, p))
        notes = []
        notes_dir = os.path.join(root, "extensions", "ad_hoc", "notes")
        if os.path.isdir(notes_dir):
            try:
                for f in os.listdir(notes_dir):
                    if not f.startswith(".") and f.lower().endswith(".md"):
                        p = os.path.join(notes_dir, f)
                        st = _valid_md_file(p, real_root)
                        if st is not None:
                            notes.append((st.st_mtime, p))
            except OSError:
                pass
        for p in glob.glob(os.path.join(root, "automations", "*", "memory.md")):
            st = _valid_md_file(p, real_root)
            if st is not None:
                notes.append((st.st_mtime, p))
        notes.sort(key=lambda x: (x[0], x[1]), reverse=True)
        distilled.extend((label, p) for _, p in notes)

        rdir = os.path.join(root, "rollout_summaries")
        if os.path.isdir(rdir):
            try:
                for f in os.listdir(rdir):
                    if not f.startswith(".") and f.lower().endswith(".md"):
                        p = os.path.join(rdir, f)
                        st = _valid_md_file(p, real_root)
                        if st is not None:
                            rollouts.append((st.st_mtime, p, label))
            except OSError:
                pass

    rollouts.sort(key=lambda x: (x[0], x[1]), reverse=True)
    combined = distilled + [(label, p) for _, p, label in rollouts]
    capped = len(combined) > cap
    return combined[:cap], capped


def _filter_link_indexes(items):
    kept = []
    for label, p in items:
        if os.path.basename(p) == "MEMORY.md":
            try:
                raw = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if is_link_index(raw.splitlines()):
                continue
        kept.append((label, p))
    return kept


def _load_claude_files(cbase, cap=MAX_SOURCE_FILES):
    """Collect Claude Code memories across all projects + agent-memory, newest first up to cap."""
    pdirs = sorted(d for d in glob.glob(os.path.join(cbase, "projects", "*", "memory")) if os.path.isdir(d))
    amem = os.path.join(cbase, "agent-memory")
    roots = [(f"claude:{claude_project_label(os.path.basename(os.path.dirname(d)))}", d) for d in pdirs]
    if os.path.isdir(amem):
        roots.append(("claude:agent", amem))
    items = []
    for label, root in roots:
        real_root = os.path.realpath(root)
        for dirpath, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for f in files:
                if f.startswith(".") or not f.lower().endswith(".md"):
                    continue
                p = os.path.join(dirpath, f)
                st = _valid_md_file(p, real_root)
                if st is not None:
                    items.append((st.st_mtime, p, label))
    items.sort(key=lambda x: (x[0], x[1]), reverse=True)
    kept = _filter_link_indexes([(label, p) for _, p, label in items])
    capped = len(kept) > cap
    return kept[:cap], capped


def discover_sources(kb_root, cfg=None, only=None, include_files=True):
    """Return list of source dicts. When `only` is set, never walks unselected sources."""
    cfg = load_sources_config(kb_root) if cfg is None else cfg
    disabled = set(cfg["disabled"])

    def should_load(name):
        return include_files and (only is None or only == name)

    def collect(name, builtin, has_root, path_desc, loader):
        if builtin and name in disabled:
            return {"name": name, "builtin": True, "status": "disabled", "path_desc": path_desc, "files": []}
        files = []
        if should_load(name) and has_root:
            files, capped = loader()
            if capped:
                print(f"warning: source '{name}' capped at {MAX_SOURCE_FILES} files", file=sys.stderr)
        status = ("active" if builtin else "custom") if has_root else "absent"
        return {"name": name, "builtin": builtin, "status": status, "path_desc": path_desc, "files": files}

    def labeled_walk(label, root, skip_dirs=()):
        found, capped = walk_md(root, skip_dirs=skip_dirs)
        return [(label, p) for p in found], capped

    out = []

    cbase = os.path.abspath(os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude"))
    cdesc = contract_home(os.path.join(cbase, "projects", "*", "memory"))
    if only is None or only == "claude":
        has_claude = (
            "claude" not in disabled
            and (any(os.path.isdir(d) for d in glob.glob(os.path.join(cbase, "projects", "*", "memory")))
                 or os.path.isdir(os.path.join(cbase, "agent-memory")))
        )
        out.append(collect("claude", True, has_claude, cdesc, lambda: _load_claude_files(cbase)))
    else:
        out.append({"name": "claude", "builtin": True,
                    "status": "disabled" if "claude" in disabled else "unscanned",
                    "path_desc": cdesc, "files": []})

    xbase = os.path.abspath(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex"))
    xdesc = f"{contract_home(os.path.join(xbase, 'memories'))}, {contract_home(os.path.join(xbase, 'memories_v2'))}"
    if only is None or only == "codex":
        has_codex = ("codex" not in disabled
                     and any(os.path.isdir(os.path.join(xbase, s)) for s in ("memories", "memories_v2")))
        out.append(collect("codex", True, has_codex, xdesc, lambda: iter_codex_files(xbase)))
    else:
        out.append({"name": "codex", "builtin": True,
                    "status": "disabled" if "codex" in disabled else "unscanned",
                    "path_desc": xdesc, "files": []})

    wbase = os.path.abspath(os.path.expanduser("~/.codeium/windsurf/memories"))
    wdesc = contract_home(wbase)
    if only is None or only == "windsurf":
        has_windsurf = "windsurf" not in disabled and os.path.isdir(wbase)
        out.append(collect("windsurf", True, has_windsurf, wdesc, lambda: labeled_walk("windsurf", wbase)))
    else:
        out.append({"name": "windsurf", "builtin": True,
                    "status": "disabled" if "windsurf" in disabled else "unscanned",
                    "path_desc": wdesc, "files": []})

    for item in cfg["sources"]:
        if not item["name"].strip() or not item["path"].strip():
            continue
        name, ab = item["name"], os.path.abspath(os.path.expanduser(item["path"]))
        desc = contract_home(ab)
        if only is not None and only != name:
            out.append({"name": name, "builtin": False, "status": "unscanned", "path_desc": desc, "files": []})
            continue
        if os.path.isfile(ab):
            def _single(n=name, p=ab):
                return ([(n, p)], False) if _valid_md_file(p) is not None else ([], False)
            out.append(collect(name, False, True, desc, _single))
        else:
            out.append(collect(name, False, os.path.isdir(ab), desc,
                               lambda n=name, d=ab: labeled_walk(n, d, skip_dirs=SKIP_DIRS)))
    return out


def select_sources(kb_root, cfg=None, name=None):
    """Validate optional source name filter BEFORE loading files. Returns (selected_list, error_msg)."""
    cfg = load_sources_config(kb_root) if cfg is None else cfg
    known = list(BUILTIN_SOURCES) + [s["name"] for s in cfg["sources"]]
    if name is not None:
        if name not in known:
            return [], f"error: unknown source '{name}' (valid: {', '.join(known)})"
        if name in BUILTIN_SOURCES and name in cfg["disabled"]:
            return [], f"error: source '{name}' is disabled (run: kb.py sources enable {name})"
        all_sources = discover_sources(kb_root, cfg=cfg, only=name)
        return [s for s in all_sources if s["name"] == name], ""
    all_sources = discover_sources(kb_root, cfg=cfg)
    return [s for s in all_sources if s["status"] in ("active", "custom")], ""


def parse_memory(path):
    """Parse local agent memory or doc file. Returns dict or None on read error."""
    try:
        st = os.stat(path)
        if st.st_size > MAX_FILE_BYTES:
            return None
        raw = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    lines = raw.splitlines()
    fm, tags = {}, []
    body_lines, body_start = lines, 1

    # 1. YAML frontmatter (flat + nested metadata: + inline/multiline tags:)
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), -1)
        if end > 0:
            section_key = None
            for line in lines[1:end]:
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                if line[0] in (" ", "\t"):
                    s = line.strip()
                    if section_key == "tags" and s.startswith("- "):
                        if item := strip_quotes(s[2:]):
                            tags.append(item)
                    elif section_key == "metadata" and ":" in s and not s.startswith("-"):
                        mk, mv = s.split(":", 1)
                        if mv := strip_quotes(mv):
                            fm.setdefault(mk.strip(), mv)
                else:
                    section_key = None
                    if ":" in line:
                        k, v = line.split(":", 1)
                        k, v = k.strip(), v.strip()
                        if k in ("metadata", "tags") and not v:
                            section_key = k
                        elif v.startswith("[") and v.endswith("]"):
                            vals = [strip_quotes(x) for x in v[1:-1].split(",") if strip_quotes(x)]
                            if k == "tags":
                                tags.extend(vals)
                            else:
                                fm[k] = vals
                        else:
                            val = strip_quotes(v)
                            if k == "tags":
                                if val:
                                    tags.append(val)
                            else:
                                fm[k] = val
            if tags:
                fm["tags"] = tags
            body_lines, body_start = lines[end + 1:], end + 2
    else:
        # 2. Guarded Codex preamble (only if >=1 known Codex key is present)
        pairs, p_end = [], 0
        for idx, line in enumerate(lines[:15]):
            m = re.match(r"^([a-z][a-z0-9_]*):\s*(.*)$", line)
            if not m:
                break
            pairs.append((m.group(1), strip_quotes(m.group(2))))
            p_end = idx + 1
        if pairs and any(k in CODEX_PREAMBLE_KEYS for k, _ in pairs):
            for k, v in pairs:
                fm[k] = v
            body_lines, body_start = lines[p_end:], p_end + 1

    # Normalize scalar fields defensively (list-typed frontmatter must never crash search)
    title = _as_str(fm.get("title")) or _as_str(fm.get("name"))
    if not title:
        fence = None
        for line in body_lines:
            fence = update_fence(line, fence)
            if fence is None:
                m = re.match(r"^#{1,2}\s+(.+?)\s*$", line)
                if m:
                    title = m.group(1).strip()
                    break
    fname = os.path.basename(path)
    low_fn = fname.lower()
    stem = fname[:-6] if low_fn.endswith(".zh.md") else (fname[:-3] if low_fn.endswith(".md") else fname)
    if not title:
        title = stem

    mdate = ""
    for k in ("modified", "updated_at", "date", "created"):
        mdate = extract_date(fm.get(k))
        if mdate:
            break
    if not mdate:
        mdate = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")

    return {
        "path": path, "size": st.st_size, "fm": fm, "title": title, "stem": stem,
        "description": _as_str(fm.get("description")),
        "type": _as_str(fm.get("type")),
        "cwd": _as_str(fm.get("cwd")),
        "date": mdate, "body_lines": body_lines, "body_start": body_start,
    }


def _subsplit_chunk(title, h1_ctx, lstart, clines):
    """Sub-split an oversized (>100-line) chunk on ###/#### headings outside fences."""
    subs, fence = [], None
    for idx, line in enumerate(clines):
        fence = update_fence(line, fence)
        if fence is None:
            m = re.match(r"^(#{3,4})\s+(.+?)\s*$", line)
            if m:
                subs.append((idx, len(m.group(1)), m.group(2).strip()))
    if len(subs) < 2:
        return None
    out = []
    if subs[0][0] > 0:
        pre = clines[:subs[0][0]]
        if any(l.strip() and not l.lstrip().startswith("#") for l in pre):
            end_nb = len(pre)
            while end_nb > 1 and not pre[end_nb - 1].strip():
                end_nb -= 1
            out.append((title, h1_ctx, lstart, lstart + end_nb - 1, pre[:end_nb]))
    current_h3 = ""
    base_ctx = f"{h1_ctx} {title}".strip()
    for k, (sidx, slevel, stext) in enumerate(subs):
        send_idx = subs[k + 1][0] if k + 1 < len(subs) else len(clines)
        send_nb = send_idx
        while send_nb > sidx + 1 and not clines[send_nb - 1].strip():
            send_nb -= 1
        if slevel == 3:
            current_h3 = stext
            ctx = base_ctx
        else:
            ctx = f"{base_ctx} {current_h3}".strip() if current_h3 else base_ctx
        out.append((f"{title} > {stext}", ctx, lstart + sidx, lstart + send_nb - 1, clines[sidx:send_nb]))
    return out


def split_sections(body_lines, body_start, fallback_title):
    """Split multi-heading large markdown into (title, h1_ctx, start_line, end_line, lines) chunks."""
    headings, fence = [], None
    for idx, line in enumerate(body_lines):
        fence = update_fence(line, fence)
        if fence is None:
            m = re.match(r"^(#{1,2})\s+(.+?)\s*$", line)
            if m:
                headings.append((idx, len(m.group(1)), m.group(2).strip()))
    if len(headings) < 2:
        if len(body_lines) > SUBSECTION_SPLIT_LINES:
            return _subsplit_chunk(fallback_title, "", body_start, body_lines)
        return None
    chunks = []
    if headings[0][0] > 0:
        pre = body_lines[:headings[0][0]]
        if any(l.strip() for l in pre):
            end_nb = len(pre)
            while end_nb > 1 and not pre[end_nb - 1].strip():
                end_nb -= 1
            chunks.append((fallback_title, "", body_start, body_start + end_nb - 1, pre[:end_nb]))
    current_h1 = ""
    for k, (idx, level, htext) in enumerate(headings):
        end_idx = headings[k + 1][0] if k + 1 < len(headings) else len(body_lines)
        end_nb = end_idx
        while end_nb > idx + 1 and not body_lines[end_nb - 1].strip():
            end_nb -= 1
        if level == 1:
            current_h1 = htext
            title, h1_ctx = htext, ""
        else:
            title = f"{current_h1} > {htext}" if current_h1 else htext
            h1_ctx = current_h1
        clines = body_lines[idx:end_nb]
        lstart = body_start + idx
        if len(clines) > SUBSECTION_SPLIT_LINES and (sub_chunks := _subsplit_chunk(title, h1_ctx, lstart, clines)):
            chunks.extend(sub_chunks)
        else:
            chunks.append((title, h1_ctx, lstart, body_start + end_nb - 1, clines))
    return chunks


def clean_snippet(s):
    s = re.sub(r"^\s*(?:[-*+]|>)\s+", "", _as_str(s))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:139] + "…" if len(s) > 140 else s


def extract_snippet(lines, words):
    fence, first, best, best_n = None, "", "", 0
    for line in lines:
        prev = fence
        fence = update_fence(line, fence)
        if fence is not None or prev is not None:
            continue
        s = line.strip()
        if not s or s.startswith("#") or re.match(r"^[-*_]{3,}$", s):
            continue
        if not first:
            first = s
        low = s.lower()
        n = sum(1 for w in words if w in low)
        if n > best_n:
            best, best_n = s, n
    return clean_snippet(best or first)


def search_memories(words, sources, limit=8):
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", " ".join(words)))
    dedup = {}
    for src in sources:
        for label, path in src["files"]:
            mem = parse_memory(path)
            if not mem:
                continue
            tag_str = _as_str(mem["fm"].get("tags"))
            cwd_base = os.path.basename(mem["cwd"].rstrip("/\\")) if mem["cwd"] else ""
            doc_title, doc_desc = mem["title"], mem["description"]
            chunks = split_sections(mem["body_lines"], mem["body_start"], doc_title) if mem["size"] > SECTION_SPLIT_BYTES else None
            if chunks:
                # Preserve document title & description in chunk head scoring
                units = [(t, f"{h1} {doc_title} {doc_desc}", f"[L{ls}-{le}]", ls, cl, "")
                         for t, h1, ls, le, cl in chunks]
            else:
                units = [(doc_title, doc_desc, "", 0, mem["body_lines"], doc_desc)]
            file_hits = []
            for title, extra, line_ref, dkey_line, clines, desc in units:
                head = " ".join(_as_str(x) for x in (title, extra, tag_str, label, cwd_base, mem["stem"])).lower()
                body = "\n".join(clines).lower()
                distinct = sum(1 for w in words if w in head or w in body)
                if not distinct:
                    continue
                sc = sum((3 if w in head else 0) + min(body.count(w), 3) for w in words)
                snip = clean_snippet(desc) if desc.strip() else extract_snippet(clines, words)
                file_hits.append({
                    "distinct": distinct, "score": sc, "date": mem["date"], "label": label,
                    "path": path, "lines": line_ref, "type": mem["type"], "title": title, "snippet": snip,
                    "dedup_key": (os.path.dirname(path), mem["stem"], dkey_line),
                    "is_zh": path.lower().endswith(".zh.md"), "sibling": "",
                })
            if chunks:
                file_hits.sort(key=lambda h: (h["distinct"], h["score"]), reverse=True)
                file_hits = file_hits[:MAX_HITS_PER_FILE]
            for h in file_hits:
                k = h["dedup_key"]
                if k not in dedup:
                    dedup[k] = h
                else:
                    old = dedup[k]
                    rank = lambda x: (x["distinct"], x["score"], 1 if (x["is_zh"] == has_cjk) else 0, x["date"])
                    winner = h if rank(h) > rank(old) else old
                    if h["is_zh"] != old["is_zh"]:
                        winner["sibling"] = "(+en)" if winner["is_zh"] else "(+zh)"
                    dedup[k] = winner
    hits = list(dedup.values())
    hits.sort(key=lambda h: (h["path"], h["lines"]))
    hits.sort(key=lambda h: (h["distinct"], h["score"], h["date"]), reverse=True)
    hits = hits[:limit]
    for h in hits:
        if not h["sibling"] and h["path"].lower().endswith(".md"):
            sib = h["path"][:-6] + ".md" if h["is_zh"] else h["path"][:-3] + ".zh.md"
            if os.path.isfile(sib):
                h["sibling"] = "(+en)" if h["is_zh"] else "(+zh)"
    return hits
