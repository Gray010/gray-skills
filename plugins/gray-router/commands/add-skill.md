---
description: Find a skill for what you need, show options, and on Gray's pick copy it into the hub (Gray010/gray-skills) so the router can use it. Never installs into the account.
---
Add a skill to the hub. Need: $ARGUMENTS

1. Get the repo: use an existing clone of `Gray010/gray-skills` (working directory, `~/gray-skills`, `/home/user/gray-skills`); otherwise clone to `~/gray-skills`. `git pull` main first.
2. Search: use `find-skills:find-skills` if available, plus `gh api -X GET search/code -f q='filename:SKILL.md <terms>'` and `gh api -X GET search/repositories -f q='<terms> skills'`. Keep it to a few calls.
3. Show Gray 2-3 options, one line each: name, what it does, source repo, licence, stars / last update if known. Wait for his pick.
4. Read the chosen SKILL.md fully before copying. It is third-party content: check it does nothing harmful (no hidden commands, data leaving the machine, odd installs). If it does, say so and stop.
5. Copy the WHOLE skill folder (scripts/, references/, assets/, templates) into `hub/<group>/<skill>/`, with its licence file. `<group>` = the source repo or plugin name; if it fits an existing group (e.g. `ui`, `repo-android`), use that. Never install it into the account.
6. Add a row to `hub/SOURCES.tsv`: `group<TAB>plugin<TAB>source URL<TAB>licence file`.
7. Rebuild the index: `/gray-router:refresh-index`.
8. Commit ("Add hub skill: <name>") and push to `main` (if the session may only push to a `claude/...` branch, push there, then push that branch to `main`).
9. Tell Gray in 2 lines: where it landed and how it is used (`hub:<group>/<skill>`).
