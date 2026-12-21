# Gray's skills: final setup

Last updated: 2026-12-21.

## How it works

- **Installed** skills live in the Claude account and work in every chat (plain chats and Code).
- **Hub** skills live in this repo under `hub/` and are never installed. The `gray-router` skill finds them in its index and pulls just the skill it needs. Pulling them needs a **Code chat** (cloud session or the desktop Code tab). They are not reachable from plain chats.
- Where the router gets a hub skill: a local clone of this repo first, otherwise GitHub (`main` branch).

## Commands

| Command | What it does |
|---|---|
| `/gray-router:add-skill <need>` | Searches for skills, shows 2-3 options, and adds the one you pick to `hub/` |
| `/gray-router:update-hub [group]` | Re-pulls hub skills from their original sources (listed in `hub/SOURCES.tsv`) |
| `/gray-router:refresh-index` | Rebuilds the router's index; add `--drop-missing` after uninstalling plugins |

Editing `grayboss` (how Claude talks to Gray): ask Claude in a Code chat. Claude edits `plugins/grayboss`, raises the version number and pushes to `main`; the account then picks up the new version.

## Stays installed (about 160 skills)

| Group | Skills |
|---|---|
| Core | `gray-router`, `grayboss`, `superpowers` (15), `ponytail` (6), `claude-mem` (34), `context-mode` (3), `active-memory` (5), `hookify`, `foreman`, `find-skills`, `todo-do-it` |
| Writing | `humanizer`, `humanize-writing`, `prompt-optimizer`, `prompt-master`, `content-research-writer` |
| Learning / thinking | `distill`, `socratic-reading`, `reading-companion`, `go-deeper`, `discernment-nudge`, `interview-me`, `forge-or-scrap`, `termkeeper`, `academy-guide` |
| Medical | `symptom-workup` |
| Kotlin code checker | `kotlinsense` (3); installed on the laptop/VM; it runs a background tool, so it can't live in the hub |
| Anthropic built-ins (47) | Part of the account and can't be uninstalled: docx, pdf, pptx, xlsx, learn, deep-research, skill-creator, canvas-design, and more |

## In the hub (605 skills)

| Area | Groups (skill count) |
|---|---|
| OET teaching | `education-agent-skills` (165) |
| Social media / business | `social-media-skills` (106), `founder-skill` (11), `marketing` (8) |
| Trading | `trader-skill` (11) |
| Android (from the project repos) | `repo-android` (Compose, Kotlin, ML/Gemma, widgets, performance) |
| Architecture | `architecture-built-environment-academy` (73) |
| 3D / animation / motion | 13 `threejs-*`, `gsap-scrolltrigger`, `animejs`, `motion`, `react-spring-physics`, `babylonjs-engine`, `aframe-webxr`, `blender-web-pipeline`, `lightweight-3d-effects`, `animated-component-libraries`, `animation-components` (5), `animation-performance`, `animation-vocabulary`, `extended-3d-scroll` (6), `core-3d-animation` (5), `authoring-motion` (4), `animate`, `animate-expo`, `choreograph`, `gestures`, `emil-design-eng`, `apple-design`, `mobile-native`, `improve-animations`, `remove-animations`, `review-animations`, `find-animation-opportunities` |
| Design / UI | `design` (7), `design-drift` (4, plus 87 brand style guides), `impeccable`, `frontend-design`, `modern-web-design`, `taste`, `learn-taste`, `smooth-ux`, `break-ui`, `ask-sonner`, `pick-ui-library`, `prototype` |
| Video | `remotion` (12), `ffmpeg-llm`, `video-shotcraft`, `watch-video`, `letmewatch` |
| Dev / data | `engineering` (10), `data` (10), `amd-skills`, `incident-rca` (3), `claude-api`, `cowork-plugin-management` (2) |
| Copies of built-ins | `example-skills` (12), `document-skills` (4) |
| Other | `dreamy-home-style-room-planner` (3) |

Sources and licences for every group: `hub/SOURCES.tsv` and the licence file in each group folder.

## Project repos

- Companion and Lantern keep only the 8 `core-egm-*` skills in `.claude/skills/`; they depend on files inside each repo. Their Android skills now come from `hub/repo-android/`.
- video-player and stock-screener were not changed.

## To do (Gray, in the Claude app)

1. Update the `grays-skills` store, so `gray-router` and `grayboss` get their new versions.
2. Install `grayboss`, then uninstall `how-to-talk-to-me`.
3. Uninstall these plugins (they are in the hub now):
   - `education-agent-skills`, `social-media-skills`, `founder-skill`, `marketing`, `trader-skill`
   - `architecture-built-environment-academy`
   - `threejs-animation`, `threejs-asset-pipeline`, `threejs-fundamentals`, `threejs-geometry`, `threejs-interaction`, `threejs-lighting`, `threejs-loaders`, `threejs-materials`, `threejs-performance`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-textures`, `threejs-webgl`
   - `gsap-scrolltrigger`, `animejs`, `motion`, `react-spring-physics`, `babylonjs-engine`, `aframe-webxr`, `blender-web-pipeline`, `lightweight-3d-effects`, `animated-component-libraries`, `animation-components`, `animation-performance`, `animation-vocabulary`, `extended-3d-scroll`, `core-3d-animation`, `authoring-motion`, `animate`, `animate-expo`, `choreograph`, `gestures`, `emil-design-eng`, `apple-design`, `mobile-native`, `improve-animations`, `remove-animations`, `review-animations`, `find-animation-opportunities`
   - `design`, `design-drift`, `impeccable`, `frontend-design`, `modern-web-design`, `taste`, `learn-taste`, `smooth-ux`, `break-ui`, `ask-sonner`, `pick-ui-library`, `prototype`
   - `remotion`, `ffmpeg-llm`, `video-shotcraft`, `watch-video`, `letmewatch`
   - `engineering`, `data`, `amd-skills`, `incident-rca`, `claude-api`, `cowork-plugin-management`, `example-skills`, `document-skills`, `dreamy-home-style-room-planner`
4. Run `/gray-router:refresh-index --drop-missing` to clear stale rows.
5. In a chat on the VM: clone this repo to `/home/gray/gray-skills`, so desktop Code chats read hub skills from disk.
