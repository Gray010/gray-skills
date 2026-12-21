# gray-router

- SessionStart hook: reminds Claude to load the skill-router before any task bigger than a quick question.
- skill-router skill: must-use table plus a searchable index of every installed skill plus the hub skills (`hub:` rows, pulled on demand from `hub/` in this repo; `parked/` is never indexed).
- Refresh the index after adding/removing skills: `/gray-router:refresh-index` (rescans installed skills and `hub/`, updates the repo, bumps the version, pushes to main). Add `--drop-missing` to remove skills not installed on the machine you run it on.
