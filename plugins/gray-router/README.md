# gray-router

- SessionStart hook: reminds Claude to load the skill-router before any task bigger than a quick question.
- skill-router skill: must-use table plus a searchable index of every installed skill.
- Refresh the index after adding/removing skills: `/gray-router:refresh-index` (rescans, updates the repo, bumps the version, pushes to main). Add `--drop-missing` to remove skills not installed on the machine you run it on.
