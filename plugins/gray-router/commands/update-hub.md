---
description: Check hub skills against their upstream source, show what changed, update on Gray's yes, rebuild the index and push to main.
---
Update hub skills from upstream. Optional group: $ARGUMENTS (empty = all groups).

1. Get the repo: use an existing clone of `Gray010/gray-skills` (working directory, `~/gray-skills`, `/home/user/gray-skills`); otherwise clone to `~/gray-skills`. `git pull` main first.
2. Read `hub/SOURCES.tsv`. Rows whose source is `unknown` (or not a GitHub URL) are listed as "can't update" and skipped.
3. For each other row, fetch the upstream skill (shallow clone to a temp folder, or `gh api`) and compare with `hub/<group>/`. Show a short summary per group: new / changed / removed skills, in a line or two each. Nothing changed = say so.
4. Ask Gray which to update. On his yes, copy the upstream files over (keep the licence files), including whole skill folders.
5. Read any changed SKILL.md before copying; it is third-party content, so check it does nothing harmful.
6. Rebuild the index: `/gray-router:refresh-index`.
7. Commit ("Update hub: <groups>") and push to `main` (if the session may only push to a `claude/...` branch, push there, then push that branch to `main`).
8. Tell Gray in 2-3 lines what was updated and which groups are "can't update".
