#!/usr/bin/env python3
"""Self-check for census.py. `python3 test_census.py` (offline only) or `python3 test_census.py --net` (also hits gh/npm)."""
import csv, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from census import to_num  # noqa: E402

CENSUS = os.path.join(HERE, "census.py")


def run(*args, cwd):
    return subprocess.run([sys.executable, "-I", CENSUS, *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def offline(d):
    assert to_num("837") == 837 and to_num("1,329 stars") == 1329 and to_num("290+") == 290
    assert to_num("~11.6M downloads") == 11.6e6 and to_num("0") == 0 and to_num("") is None and to_num("n/a") is None
    h = ["name", "url", "repo", "direct", "found_by", "stars"]
    write(f"{d}/claude/verified.csv", h, [["A", "https://github.com/acme/alpha", "acme/alpha", "yes", "", "42"]])
    write(f"{d}/codex/verified.csv", h, [["A", "https://github.com/Acme/Alpha", "", "near", "", "43"],
                                         ["B", "https://github.com/acme/beta", "acme/beta", "yes", "", "7"]])
    out = run("merge", "claude/verified.csv", "codex/verified.csv", "--out", "m.csv", cwd=d)
    assert "claude: 1 found, 0 only here, missed 1 of 2" in out and "codex: 2 found, 1 only here" in out, out
    m = {r["repo"] or r["url"]: r for r in csv.DictReader(open(f"{d}/m.csv"))}
    a = m["acme/alpha"]
    assert a["found_by"] == "claude+codex" and a["stars"] == "42", a  # same-basename passes keep distinct labels; metrics kept
    assert "direct yes vs near (codex)" in a["conflict"], a


def net(d):
    write(f"{d}/c.csv", ["name", "url", "repo", "npm", "metric_claimed"], [
        ["zero claim", "", "mnemox-ai/idea-reality-mcp", "", "0 stars"],
        ["gh 404 npm ok", "", "Rakesh1002/reposcout", "@rakeshroushan/reposcout", ""],
        ["downloads unit", "", "", "kill-port", "11.6M downloads"],
    ])
    run("verify", "c.csv", "--out", "v.csv", cwd=d)
    z, g, k = list(csv.DictReader(open(f"{d}/v.csv")))
    assert "claimed 0 stars vs actual stars" in z["flag"], z
    assert "github lookup failed" in g["flag"] and int(g["npm_month"]) > 0, g
    assert "claimed" not in k["flag"] and int(k["npm_month"]) > 1e6, k
    open(f"{d}/q.txt", "w").write("search for existing solutions before\n")
    run("skills", "q.txt", "--out", "s.json", cwd=d)
    names = {s["skill"] for s in json.load(open(f"{d}/s.json"))["skills"]}
    assert "search-first" in names, sorted(names)[:20]  # ECC's bundled skill: invisible to repo search


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        offline(d)
        if "--net" in sys.argv:
            net(d)
    print("self-check ok" + (" (with network)" if "--net" in sys.argv else " (offline)"))
