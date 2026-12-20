# gray-router

- SessionStart hook: reminds Claude to load the skill-router before any task bigger than a quick question.
- skill-router skill: must-use table plus a searchable index of every installed skill.
- Refresh the index after adding/removing skills: `python3 skills/skill-router/scripts/build_index.py skills/skill-router/references/index.tsv`
