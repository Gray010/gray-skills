# Skill hub

- `hub/<group>/<skill>/` = skills not installed anywhere. `gray-router` indexes them as `hub:<group>/<skill>` and pulls one on demand (local clone, else `gh api` from `Gray010/gray-skills`). See "Hub skills" in the router's SKILL.md.
- `group` = the plugin the skills came from (`repo-android` = the Android skills formerly copied into each app repo).
- `SOURCES.tsv`: group, plugin, source, licence file. Licence files sit in each group folder.
- `hub/` is not listed in `.claude-plugin/marketplace.json`, so none of it is installable or loaded.
- Rebuild the index after changes: `/gray-router:refresh-index`.
