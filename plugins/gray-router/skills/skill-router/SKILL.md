---
name: skill-router
description: "Use at the start of any task for Gray bigger than a quick factual answer: writing, prompts, documents, code, apps, trading, teaching, social media, design, video, research or planning. Finds and loads the right installed skills automatically, so none are forgotten."
---

# Skill router

Gray has ~600 skills installed. Their descriptions get cut off in the skill list, so they are easy to miss. This router makes sure the right ones get used **without him asking**.

## How to use (every real task)

A **real task** is anything Gray wants produced, changed, fixed, reviewed, decided or analysed, however small, even if the answer is just text in chat. A caption, a practice question, a buy/sell call and "which chart?" are all real tasks. Only casual chat, one-line facts and short replies that continue the current task ("ok", "yes", "2") are exempt.

1. **Find the matches first**, before answering and before asking Gray any questions. Check the must-use table below. If no row matches, search the full index with 2-4 keywords:
   `grep -iE "word1|word2" <this skill's folder>/references/index.tsv | cut -c1-300`
   Each line is `plugin:skill-name<TAB>full description`.
2. **Pick the best fit.** The first skill in a table row is the default; another one wins when it suits this task better. Otherwise take the most specific skill, then an installed one over one that must be fetched. The same skill in two plugins counts once: use the standalone plugin, not the bundle.
3. **Load it** and follow it. One skill per job. Use several (3 at most) only when each does a different job.
4. **Start the reply with the skill list.** Gray wants to see his options, not just your pick. List every skill that could do this job: all the ones in the matching table row, plus any that fit from the index search. Mark the one you used:
   > **Skills for this:**
   > 1. `humanizer`: removes AI patterns ← using this
   > 2. `humanize-writing`: rewrites for a specific reader
   >
   > Reply with a number to switch.

   Then carry on with your pick straight away. Other forms:
   - Only one skill exists for the job: "Using `distill`."
   - Different jobs in order: put the chain on the marked line, "`caption-writer` → `humanizer` ← using these".
   - None fits after checking the table and the index: "No skill: <reason>."
5. **If redoing the work would be expensive** (video, big build, long document) and several fit, show the list and wait for his choice.
6. **If he switches you twice on the same kind of job**, offer to change the default in the table.

## `hub:` names

`hub:<group>/<skill>` may be installed on this machine. **If `<group>:<skill>` is in your skill list, call it with the Skill tool.** If it isn't, fetch it as described under "Hub skills".

## Must-use table

| When the task is… | Use |
|---|---|
| Writing or improving a prompt for any AI, or Gray pastes a rough prompt | `prompt-optimizer:optimize`; `prompt-master:prompt-master` when he writes `pm:` or `ep:` |
| Deciding which Claude model/effort a task needs (to save usage) | `prompt-master:prompt-master` (`ep:` mode) |
| Any text Gray will send or publish (post, email, brochure, article) | draft it, then `humanizer:humanizer` |
| Making text sound less like AI | `humanizer:humanizer`; also `humanize-writing:humanize-writing` |
| Stock analysis, screening, risk, position sizing, alerts | `hub:trader-skill/trader-screener`, `trader-risk`, `trader-analyst`, `trader-alerts` (search index `hub:trader-skill/`) |
| OET teaching: lessons, rubrics, practice questions, feedback, webinars | search index `hub:education-agent-skills/` (e.g. lesson, rubric, retrieval, feedback, hint); needs a Code session |
| Instagram / reels / captions / hooks / content calendar for the business | search index `hub:social-media-skills/` (e.g. `instagram-growth`, `reels-script`, `caption-writer`, `content-calendar`) |
| Business plan, pricing, offers, marketing, competitors | search index `hub:founder-skill/` (e.g. `founder-plan`, `founder-pricing`, `founder-offer`) and `hub:marketing/` |
| Testing a new idea (app, business) | `forge-or-scrap:validate` |
| Making a task more ambitious / thorough | `go-deeper:go-deeper` |
| Learning a skill or topic from expert consensus | `distill:distill` |
| Gray wants to understand something (teach, explain, quiz) | `anthropic-skills:learn` or `socratic-reading:socratic-reading` |
| Bug, error, something broken in code | `superpowers:systematic-debugging`; also `hub:engineering/debug` |
| Planning a new app or feature (pet app, NAS, screener, LED, kundli) | `superpowers:brainstorming`, then `superpowers:writing-plans` |
| Android / Kotlin code | `kotlinsense:kotlin-android-patterns`, `kotlinsense:kotlin-diagnostics`; also search index for `hub:repo-android/` (compose, workmanager, glance, litert, ...) |
| Web UI design, landing pages | `hub:frontend-design/frontend-design`, `hub:impeccable/impeccable` |
| Animation or 3D on the web | search index (`hub:` rows): `gsap`, `threejs`, `motion`, `animejs`, `lottie` |
| Making or editing video | `hub:remotion/*`, `hub:ffmpeg-llm/ffmpeg-command`, `hub:video-shotcraft/video-shotcraft` |
| Watching or analysing a video file/link | `hub:watch-video/watch-video` or `hub:letmewatch/letmewatch` |
| Data analysis, charts, dashboards | `hub:data/*` (`analyze`, `create-viz`, `data-visualization`, `build-dashboard`) |
| Word / PDF / PowerPoint / Excel files | `anthropic-skills:docx`, `pdf`, `pptx`, `xlsx` |
| Reading a book with Gray | `reading-companion:reading-companion` |
| After a big recommendation or plan he may act on | `discernment-nudge:discernment-nudge` |

## Hub skills

- For a `hub:` skill that isn't in your skill list, first look for a local clone (`/home/user/gray-skills`, `~/gray-skills`, `/home/gray/gray-skills`) and read `hub/<group>/<skill>/SKILL.md`. Otherwise fetch it:
  `gh api "repos/Gray010/gray-skills/contents/hub/<group>/<skill>/SKILL.md" -H "Accept: application/vnd.github.raw"` (fine for a skill that is only a SKILL.md).
- A skill with `scripts/`, `references/`, `assets/` or templates needs its whole folder: use the local clone, else a sparse clone (pull if it exists):
  `git clone --depth 1 --filter=blob:none --sparse https://github.com/Gray010/gray-skills ~/.cache/gray-skills` then `git -C ~/.cache/gray-skills sparse-checkout add hub/<group>/<skill>`.
- Need a skill that isn't in the hub? `/gray-router:add-skill <what you need>`. Hub copies out of date? `/gray-router:update-hub`.
- In a cloud Code session where gray-skills isn't attached, attach it with the add_repo tool first.
- No local clone and no GitHub (plain chat)? Skip `hub:` rows.
- Follow the SKILL.md as if loaded with the Skill tool, and tell Gray which hub skill you're using.

## Rules

- Gray's `GrayBoss` skill and preferences still apply: ask before building or heavy usage, but **don't ask permission to use a skill**; just say which one (step 5 is the only exception).
- If a skill clearly would help but isn't installed, name it and say what it adds.
- If the index seems stale (skills added or removed), tell Gray to run `/gray-router:refresh-index`.
