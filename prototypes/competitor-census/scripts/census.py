#!/usr/bin/env python3
"""competitor-census helper: GitHub repo sweep, SKILL.md code search, API verification, and merge of independent passes.
Stdlib only; GitHub calls go through the authenticated `gh` CLI."""
import argparse, csv, json, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

COLS = ["name", "url", "repo", "npm", "channel", "category", "direct", "metric_claimed", "summary", "evidence_url", "found_by"]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gh(path, **params):
    args = ["gh", "api", "-X", "GET", path] + [x for k, v in params.items() for x in ("-f", f"{k}={v}")]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout)


def norm(row):
    """Merge key: owner/name for GitHub, else the URL without scheme/trailing slash."""
    if row.get("repo"):
        return row["repo"].strip().lower()
    u = (row.get("url") or "").lower().split("://")[-1].rstrip("/")
    if u.startswith("github.com/"):
        return "/".join(u.split("/")[1:3])
    return u or (row.get("name") or "").lower()


def read_queries(path):
    return [q.strip() for q in open(path) if q.strip() and not q.startswith("#")]


def sweep(a):
    queries = read_queries(a.queries)
    seen, log = {}, []
    for q in queries:
        for sort in ("stars", "best"):
            params = {"q": q, "per_page": a.per_page}
            if sort == "stars":
                params["sort"] = "stars"
            try:
                d = gh("search/repositories", **params)
            except RuntimeError as e:
                log.append({"q": q, "sort": sort, "error": str(e)}); time.sleep(20); continue
            items = d.get("items", [])
            log.append({"q": q, "sort": sort, "total": d.get("total_count"), "got": len(items), "at": now()})
            for it in items:
                k = it["full_name"]
                row = seen.setdefault(k, {"repo": k, "url": it["html_url"], "stars": it["stargazers_count"],
                                          "desc": (it.get("description") or "")[:240], "created": it["created_at"][:10],
                                          "pushed": it["pushed_at"][:10], "queries": []})
                if q not in row["queries"]:
                    row["queries"].append(q)
            time.sleep(2.2)  # search API: 30 req/min
    rows = sorted(seen.values(), key=lambda r: -r["stars"])
    json.dump({"at": now(), "queries": log, "repos": rows}, open(a.out, "w"), indent=1)
    print(f"{len(queries)} queries, {len(rows)} unique repos -> {a.out}")


def skills(a):
    """Code search for SKILL.md files: finds skills inside bundles that repo search never shows.
    Groups copies by skill folder name (forks and awesome-lists copy the same skill many times)."""
    queries = read_queries(a.queries)
    found, log = {}, []
    for q in queries:
        try:
            d = gh("search/code", q=f"{q} filename:SKILL.md", per_page=a.per_page)
        except RuntimeError as e:
            log.append({"q": q, "error": str(e)}); time.sleep(60); continue
        items = d.get("items", [])
        log.append({"q": q, "total": d.get("total_count"), "got": len(items), "at": now()})
        for it in items:
            parts = it["path"].split("/")
            name = (parts[-2] if len(parts) > 1 else it["repository"]["name"]).lower()
            row = found.setdefault(name, {"skill": name, "copies": [], "queries": []})
            ref = f'https://github.com/{it["repository"]["full_name"]}/blob/HEAD/{it["path"]}'
            if ref not in row["copies"]:
                row["copies"].append(ref)
            if q not in row["queries"]:
                row["queries"].append(q)
        time.sleep(6.5)  # code search API: 10 req/min
    rows = sorted(found.values(), key=lambda r: (-len(r["queries"]), -len(r["copies"])))
    json.dump({"at": now(), "queries": log, "skills": rows}, open(a.out, "w"), indent=1)
    print(f"{len(queries)} queries, {len(rows)} distinct skill names -> {a.out}")


def npm_month(pkg):
    url = "https://api.npmjs.org/downloads/point/last-month/" + urllib.parse.quote(pkg, safe="@")
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r).get("downloads"), url


def to_num(x):
    """'837', '1,329 stars', '~11.6M downloads', '290+' -> float; anything else -> None."""
    t = (str(x if x is not None else "").replace(",", "").replace("~", "").split() or [""])[0].rstrip("+").lower()
    mult = {"k": 1e3, "m": 1e6}.get(t[-1:], 1)
    try:
        return float(t[:-1] if mult > 1 else t) * mult
    except ValueError:
        return None


def verify(a):
    rows = list(csv.DictReader(open(a.csv)))
    out = []
    for row in rows:
        v = {"checked_at": now(), "stars": "", "created": "", "pushed": "", "archived": "", "npm_month": "", "endpoints": "", "flag": ""}
        repo = norm(row) if (row.get("repo") or "github.com/" in (row.get("url") or "")) else ""
        if repo:  # each provider on its own: one failure must not hide the other
            try:
                d = gh(f"repos/{repo}")
                v.update(stars=d["stargazers_count"], created=d["created_at"][:10], pushed=d["pushed_at"][:10],
                         archived=d["archived"], endpoints=f"api.github.com/repos/{repo}")
                if d["full_name"].lower() != repo:
                    v["flag"] += f"renamed->{d['full_name']}; "
            except Exception as e:
                v["flag"] += f"github lookup failed: {str(e)[:80]}; "
        if row.get("npm"):
            try:
                n, url = npm_month(row["npm"])
                v["npm_month"], v["endpoints"] = n, (v["endpoints"] + " " + url).strip()
            except Exception as e:
                v["flag"] += f"npm lookup failed: {str(e)[:80]}; "
        # metric_claimed says its unit: "... downloads" = npm last month, anything else = GitHub stars
        mc = row.get("metric_claimed") or ""
        kind = "npm_month" if "download" in mc.lower() else "stars"
        claimed, actual = to_num(mc), to_num(v[kind])
        if claimed is not None and actual is not None and abs(actual - claimed) > 0.1 * max(claimed, 1):
            v["flag"] += f"claimed {mc} vs actual {kind} {actual:g}; "
        out.append({**row, **v})
    cols = list(dict.fromkeys(COLS + list(rows[0].keys()) + list(out[0].keys()))) if out else COLS
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    flagged = sum(bool(r["flag"]) for r in out)
    print(f"verified {len(out)} rows, {flagged} flagged -> {a.out}")


def merge(a):
    stems = [p.rsplit("/", 1)[-1].rsplit(".", 1)[0] for p in a.csvs]
    # claude/verified.csv + codex/verified.csv -> labels "claude", "codex"
    labels = [s if stems.count(s) == 1 or "/" not in p else p.rsplit("/", 2)[-2] for p, s in zip(a.csvs, stems)]
    merged, sources, cols = {}, {}, list(COLS)
    for path, label in zip(a.csvs, labels):
        keys = set()
        for row in csv.DictReader(open(path)):
            k = norm(row)
            if not k:
                continue
            keys.add(k)
            cur = merged.setdefault(k, {c: "" for c in COLS})
            for c, val in row.items():
                if c not in cols:
                    cols.append(c)  # keep verified metrics, not only the candidate columns
                if c == "direct" and val and cur.get(c) and val.strip().lower() != cur[c].strip().lower():
                    cur["conflict"] = cur.get("conflict", "") + f"direct {cur[c]} vs {val} ({label}); "
                if val and not cur.get(c):
                    cur[c] = val
            cur["found_by"] = "+".join(sorted(set(filter(None, cur["found_by"].split("+") + [label]))))
        sources[label] = keys
    if any("conflict" in r for r in merged.values()):
        cols.append("conflict")
    allk = set(merged)
    for label, keys in sources.items():
        others = set().union(*(v for l, v in sources.items() if l != label)) if len(sources) > 1 else set()
        print(f"{label}: {len(keys)} found, {len(keys - others)} only here, missed {len(allk - keys)} of {len(allk)}")
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval=""); w.writeheader(); w.writerows(merged.values())
    print(f"merged {len(allk)} -> {a.out} (numbers come from different times: re-run verify on it)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sweep", help="GitHub repo search over every query in a file")
    s.add_argument("queries"); s.add_argument("--out", default="github.json"); s.add_argument("--per-page", type=int, default=50)
    k = sp.add_parser("skills", help="GitHub code search for SKILL.md files (skills inside bundles)")
    k.add_argument("queries"); k.add_argument("--out", default="skills.json"); k.add_argument("--per-page", type=int, default=50)
    v = sp.add_parser("verify", help="re-fetch GitHub/npm numbers for candidates.csv")
    v.add_argument("csv"); v.add_argument("--out", default="verified.csv")
    m = sp.add_parser("merge", help="union independent candidate CSVs and report who missed what")
    m.add_argument("csvs", nargs="+"); m.add_argument("--out", default="merged.csv")
    a = p.parse_args()
    {"sweep": sweep, "skills": skills, "verify": verify, "merge": merge}[a.cmd](a)


if __name__ == "__main__":
    main()
