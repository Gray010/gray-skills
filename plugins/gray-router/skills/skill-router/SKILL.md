---
name: skill-router
description: "Use at the start of any task for Gray bigger than a quick factual answer: writing, prompts, documents, code, apps, trading, teaching, social media, design, video, research or planning. Finds and loads the right installed skills automatically, so none are forgotten."
---

# Skill router

Gray has ~600 skills installed. Their descriptions get cut off in the skill list, so they are easy to miss. This router makes sure the right ones get used **without him asking**.

## How to use (every bigger task)

1. **Check the must-use table below.** If a row matches, load that skill with the Skill tool.
2. **No match, or need more?** Search the full index with 2–4 keywords from the task:
   `grep -i "keyword" <this skill's folder>/references/index.tsv | cut -c1-300`
   Each line is `plugin:skill-name<TAB>full description`. The first column is the exact name for the Skill tool.
3. **Load at most 1–3 skills** that clearly fit. Read only those, not the whole index.
4. **Tell Gray in one line** which skill you're using, e.g. "Using `humanizer` on this draft."
5. Skip all of this for quick questions, casual chat and tiny edits.

## Must-use table

| When the task is… | Use |
|---|---|
| Writing or improving a prompt for any AI, or Gray pastes a rough prompt | `prompt-optimizer:optimize`; `prompt-master:prompt-master` when he writes `pm:` or `ep:` |
| Deciding which Claude model/effort a task needs (to save usage) | `prompt-master:prompt-master` (`ep:` mode) |
| Any text Gray will send or publish (post, email, brochure, article) | draft it, then `humanizer:humanizer` |
| Making text sound less like AI | `humanizer:humanizer` or `humanize-writing:humanize-writing` |
| Stock analysis, screening, risk, position sizing, alerts | `trader-skill:*`: `trader-screener`, `trader-risk`, `trader-budget`, `trader-analyst`, `trader-news`, `trader-alerts` |
| OET teaching: lessons, rubrics, practice questions, feedback, webinars | search index for `education-agent-skills:` (e.g. lesson, rubric, retrieval, feedback, hint) |
| Instagram / reels / captions / hooks / content calendar for the business | search index for `social-media-skills:` (e.g. `reels-script`, `caption-writer`, `hook-writer`, `instagram-growth`, `carousel-writer`) |
| Business plan, pricing, offers, marketing, competitors | `founder-skill:*` (`founder-pricing`, `founder-offer`, `founder-marketing`, `founder-plan`) or `marketing:*` |
| Testing a new idea (app, business) | `forge-or-scrap:validate` |
| Making a task more ambitious / thorough | `go-deeper:go-deeper` |
| Learning a skill or topic from expert consensus | `distill:distill` |
| Gray wants to understand something (teach, explain, quiz) | `anthropic-skills:learn` or `socratic-reading:socratic-reading` |
| Bug, error, something broken in code | `superpowers:systematic-debugging` |
| Planning a new app or feature (pet app, NAS, screener, LED, kundli) | `superpowers:brainstorming`, then `superpowers:writing-plans` |
| Android / Kotlin code | `kotlinsense:kotlin-android-patterns`, `kotlinsense:kotlin-diagnostics` |
| Web UI design, landing pages | `frontend-design:frontend-design`, `impeccable:impeccable` |
| Animation or 3D on the web | search index: `gsap`, `threejs`, `motion`, `animejs`, `lottie` |
| Making or editing video | `remotion:*`, `ffmpeg-llm:ffmpeg-command`, `video-shotcraft:video-shotcraft` |
| Watching or analysing a video file/link | `watch-video:watch-video` or `letmewatch:letmewatch` |
| Data analysis, charts, dashboards | `data:*` (`analyze`, `create-viz`, `build-dashboard`) |
| Word / PDF / PowerPoint / Excel files | `anthropic-skills:docx`, `pdf`, `pptx`, `xlsx` |
| Reading a book with Gray | `reading-companion:reading-companion` |
| After a big recommendation or plan he may act on | `discernment-nudge:discernment-nudge` |

## Rules

- Gray's `how-to-talk-to-me` skill and preferences still apply: ask before building or heavy usage, but **don't ask permission to use a skill**; just say which one.
- If a skill clearly would help but isn't installed, name it and say what it adds.
- If the index seems stale (skills added or removed), rebuild it: `python3 scripts/build_index.py references/index.tsv` from this skill's folder.
