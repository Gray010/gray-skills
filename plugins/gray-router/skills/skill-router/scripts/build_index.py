import os, re, sys
roots = [os.path.expanduser("~/.claude/plugins"), os.path.expanduser("~/.claude/skills"), "/mnt/skills"]
seen, rows = set(), []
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
        ds = " ".join(desc.group(1).replace("|","").replace(">","").split()).strip("'\"")
        p = d
        while p not in ("/", root) and not os.path.exists(os.path.join(p, ".claude-plugin/plugin.json")): p = os.path.dirname(p)
        pj = os.path.join(p, ".claude-plugin/plugin.json")
        if os.path.exists(pj):
            import json; pm = json.load(open(pj)).get("name")
            if pm: n = f"{pm}:{n}"
        ds = ds.replace("\\n", " ")
        if n in seen: continue
        seen.add(n); rows.append(f"{n}\t{ds}")
rows.sort()
open(sys.argv[1], "w").write("\n".join(rows) + "\n")
print(len(rows))
