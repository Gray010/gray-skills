# gray-router

- SessionStart hook: injects the skill-router instructions into every session, so no Skill call is needed.
- UserPromptSubmit hook: one-line reminder on every message to pick a skill before answering, and to say so when none fits.
- skill-router skill: must-use table plus a searchable index of every installed skill plus the hub skills (`hub:` rows, pulled on demand from `hub/` in this repo).
- Refresh the index after adding/removing skills: `/gray-router:refresh-index` (rescans installed skills and `hub/`, updates the repo, bumps the version, pushes to main). Add `--drop-missing` to remove skills not installed on the machine you run it on.
