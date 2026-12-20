"""Rebuild the skill index from the skills installed on this machine.

Usage: build_index.py INDEX.tsv [--drop-missing]
Merges into the existing index: installed skills are added/refreshed; old rows for
skills not installed here are kept (another machine may have them) unless --drop-missing.
"""
import os, re, sys, json

def short(n): return n.split(":")[-1]

def scan():
    roots = [os.path.expanduser("~/.claude/plugins"), os.path.expanduser("~/.claude/skills"), "/mnt/skills"]
    found = {}
    for root in roots:
        for d, _, files in os.walk(root):
            if ".trash" in d or "/.openclaw/" in d or "SKILL.md" not in files: continue
            txt = open(os.path.join(d, "SKILL.md"), errors="ignore").read()
            m = re.match(r"---\n(.*?)\n---", txt, re.S)
            if not m: continue
            fm = m.group(1)
            name = re.search(r"^name:\s*(.+)$", fm, re.M)
            desc = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", fm, re.M | re.S)
            if not name or not desc: continue
            n = name.group(1).strip().strip("'\"")
            ds = " ".join(desc.group(1).replace("|", "").replace(">", "").split()).strip("'\"").replace("\\n", " ")
            p = d
            while p not in ("/", root) and not os.path.exists(os.path.join(p, ".claude-plugin/plugin.json")): p = os.path.dirname(p)
            pj = os.path.join(p, ".claude-plugin/plugin.json")
            if os.path.exists(pj):
                pm = json.load(open(pj)).get("name")
                if pm: n = f"{pm}:{n}"
            found.setdefault(n, ds)
    return found

def merge(old, now, drop_missing):
    """Returns (rows, kept): old rows survive only if neither their name nor their plugin is installed here."""
    names = {short(n) for n in now}
    plugins = {n.split(":")[0] for n in now if ":" in n}
    kept = {n: d for n, d in old.items() if n not in now and short(n) not in names
            and (":" not in n or n.split(":")[0] not in plugins)}
    return {**now, **({} if drop_missing else kept)}, kept

def read(path):
    if not os.path.exists(path): return {}
    return dict(l.rstrip("\n").split("\t", 1) for l in open(path) if "\t" in l)

def selfcheck():
    old = {"animate": "a", "kotlinsense:x": "k", "p:gone": "g", "p:stay": "s"}
    now = {"animate:animate": "a2", "p:stay": "s2", "new:y": "n"}
    rows, kept = merge(old, now, False)
    assert set(rows) == {"animate:animate", "p:stay", "new:y", "kotlinsense:x"} and rows["p:stay"] == "s2", rows
    assert set(kept) == {"kotlinsense:x"}
    assert set(merge(old, now, True)[0]) == set(now)

if __name__ == "__main__":
    selfcheck()
    path, drop = sys.argv[1], "--drop-missing" in sys.argv
    old, now = read(path), scan()
    rows, kept = merge(old, now, drop)
    open(path, "w").write("".join(f"{n}\t{rows[n]}\n" for n in sorted(rows)))
    print(f"total {len(rows)} | added {len(set(rows) - set(old))} | removed {len(set(old) - set(rows))}")
    if kept: print(("dropped" if drop else "kept") + " (not installed here): " + ", ".join(sorted(kept)))
