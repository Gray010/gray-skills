---
description: Rescan installed skills, update the skill-router index in Gray010/gray-skills, bump the version and push to main.
---
Refresh the skill-router index in the marketplace repo. Do it straight away, no questions unless a step fails.

1. Get the repo: use an existing clone of `Gray010/gray-skills` if there is one (check the working directory and `~/gray-skills`); otherwise clone it to `~/gray-skills`. `git pull` main first.
2. From the repo root run (it also indexes the repo's `hub/` skills as `hub:` rows and never `parked/`):
   `python3 plugins/gray-router/skills/skill-router/scripts/build_index.py plugins/gray-router/skills/skill-router/references/index.tsv $ARGUMENTS`
3. If the index file did not change, say "Index already up to date" and stop.
4. Bump the patch number of `version` in `plugins/gray-router/.claude-plugin/plugin.json` (0.1.1 -> 0.1.2).
5. Commit ("Refresh skill index: <the script's summary line>") and push to `main`. If the session may only push to a `claude/...` branch, push there, then push that branch to `main` too.
6. Tell Gray in 2-3 lines: the script's summary, any "kept (not installed here)" skills, and that running `/gray-router:refresh-index --drop-missing` removes those if they are really uninstalled.
