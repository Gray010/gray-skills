"""Rebuild the skill index from the skills installed on this machine.

Usage: build_index.py INDEX.tsv [--drop-missing] | --self-test
Also indexes <repo root>/hub/**/SKILL.md as `hub:<group>/<skill>` rows. A hub row replaces any
`<group>:<skill>` plugin row. hub/design-drift/brands/* get one row, `hub:design-drift/brands`.
Merges into the existing index: installed skills are added/refreshed; old rows for
skills not installed here are kept (another machine may have them) unless --drop-missing.
"""
import os, re, sys, json

def short(n): return n.split(":")[-1]

BRANDS = "design-drift/brands"
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))

def frontmatter(path):
    txt = open(path, errors="ignore").read()
    m = re.match(r"---\n(.*?)\n---", txt, re.S)
    if not m: return None
    fm = m.group(1)
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", fm, re.M | re.S)
    if not name or not desc: return None
    ds = " ".join(desc.group(1).replace("|", "").replace(">", "").split()).strip("'\"").replace("\\n", " ")
    return name.group(1).strip().strip("'\""), ds

def hub_scan(repo):
    """Returns (rows, replaced): hub rows, plugin row names they replace."""
    rows, replaced, hub = {}, set(), os.path.join(repo, "hub")
    for d, dirs, files in os.walk(hub):
        dirs[:] = sorted(x for x in dirs if not x.startswith("_") and x != ".git" and x != "node_modules")
        if "SKILL.md" not in files: continue
        dirs[:] = []  # nested SKILL.md files belong to this skill
        rel = os.path.relpath(d, hub).replace(os.sep, "/")
        if "/" not in rel: continue  # hub/<group>/<skill> at least
        fm = frontmatter(os.path.join(d, "SKILL.md"))
        if not fm: continue
        if rel.startswith(BRANDS + "/"): continue  # covered by the one brands row
        group = rel.split("/")[0]
        rows["hub:" + rel] = fm[1]
        replaced |= {f"{group}:{fm[0]}", f"{group}:{os.path.basename(d)}"}
    bd = os.path.join(hub, BRANDS)
    if os.path.isdir(bd):  # many brand SKILL.md files have no frontmatter, so index the folder as one row
        rows["hub:" + BRANDS] = ("Brand UI style guides used by design-drift (make a UI look like a real brand): "
                                 + ", ".join(sorted(x for x in os.listdir(bd) if os.path.isdir(os.path.join(bd, x)))))
    return rows, replaced

def prune(rows, replaced):
    return {n: d for n, d in rows.items() if n not in replaced and not n.endswith(":template-skill")}  # placeholder rows

def scan():
    roots = [os.path.expanduser("~/.claude/plugins"), os.path.expanduser("~/.claude/skills"), "/mnt/skills"]
    found = {}
    for root in roots:
        for d, _, files in os.walk(root):
            if ".trash" in d or "/.openclaw/" in d or "SKILL.md" not in files: continue
            fm = frontmatter(os.path.join(d, "SKILL.md"))
            if not fm: continue
            n, ds = fm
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

def hubcheck():
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        def mk(p, name):
            os.makedirs(os.path.join(t, p)); open(os.path.join(t, p, "SKILL.md"), "w").write(f"---\nname: {name}\ndescription: d {name}\n---\n")
        mk("hub/g/s", "s"); mk("hub/g/deep/nested", "nested"); mk("hub/g/s/inner", "inner")
        mk("hub/g/_mod/x", "x"); mk("hub/design-drift/brands/b1", "b1")
        os.makedirs(os.path.join(t, "hub/design-drift/brands/b2")); open(os.path.join(t, "hub/design-drift/brands/b2/SKILL.md"), "w").write("no frontmatter")
        hub, replaced = hub_scan(t)
        assert set(hub) == {"hub:g/s", "hub:g/deep/nested", "hub:design-drift/brands"}, hub  # _mod, nested-in-skill, single brands never indexed
        assert hub["hub:design-drift/brands"].endswith("b1, b2"), hub
        old = {"g:s": "old", "g:other": "o", "q:z": "z", "q:template-skill": "t"}
        out = {**prune(old, replaced), **hub}
        assert set(out) == {"g:other", "q:z", "hub:g/s", "hub:g/deep/nested", "hub:design-drift/brands"}, out

def selfcheck():
    hubcheck()
    old = {"animate": "a", "kotlinsense:x": "k", "p:gone": "g", "p:stay": "s"}
    now = {"animate:animate": "a2", "p:stay": "s2", "new:y": "n"}
    rows, kept = merge(old, now, False)
    assert set(rows) == {"animate:animate", "p:stay", "new:y", "kotlinsense:x"} and rows["p:stay"] == "s2", rows
    assert set(kept) == {"kotlinsense:x"}
    assert set(merge(old, now, True)[0]) == set(now)

if __name__ == "__main__":
    selfcheck()
    if "--self-test" in sys.argv: print("self-test ok"); sys.exit(0)
    path, drop = sys.argv[1], "--drop-missing" in sys.argv
    hub, replaced = hub_scan(REPO)
    old, now = prune(read(path), replaced), prune({**scan(), **hub}, replaced)
    rows, kept = merge(old, now, drop)
    rows = prune(rows, replaced)
    open(path, "w").write("".join(f"{n}\t{rows[n]}\n" for n in sorted(rows)))
    print(f"total {len(rows)} | added {len(set(rows) - set(old))} | removed {len(set(old) - set(rows))}")
    if kept: print(("dropped" if drop else "kept") + " (not installed here): " + ", ".join(sorted(kept)))
