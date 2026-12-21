---
name: "taste"
description: "Reverse-engineer a website's design taste from a URL into design tokens plus Trigger-Decision-Reason-Evidence taste DNA ({domain}.md + .json). Use for '/taste URL' or 'extract X's design'. Needs Playwright MCP."
---

<!-- Bundled from github.com/senlindesign/taste-skill v1.1.0 (author: Senlin, MIT). The original references/ files are included as appendices at the end of this file. Compatibility: requires Playwright MCP. Claude Code: `claude mcp add playwright -s user -- npx -y @playwright/mcp@latest --isolated`. -->

# Taste — Reverse-Engineer a Website's Design DNA

This skill turns a URL into two files:

- **`./{domain}.md`** — human-readable. Two sections:
  - **Design Map** — practical tokens (colors, type scale, spacing, radii, shadows, grid)
  - **Taste DNA** — 3-4 opinionated trade-offs (Trigger → Decision → Reason → Evidence)
- **`./{domain}.json`** — structured. Same data, machine-parseable, for downstream tools (Cursor, Windsurf, design systems).

The pipeline rejects generic descriptions like "clean and modern". A finished `taste.md` should read like a senior designer explaining *why* this particular page made *these particular* choices — and what plausible alternatives it rejected.

## When to activate

Trigger this skill whenever the user wants to study a website's design and capture it as guidance for future design work. Catch all of these:

- Explicit slash form: `/taste <url>`
- Natural-language requests: "analyze the design of vercel.com", "what makes Stripe's site so good", "extract the design tokens from linear.app", "give me the design DNA for are.na"
- Mimicry intent: "I want my dashboard to feel like Linear", "build me a landing page in the style of <url>", "port this site's design to my project"
- Competitive research: "compare our look to <competitor>", "what design conventions does <site> use"
- Anywhere the user mentions a URL and asks about its design choices, typography, colors, spacing, philosophy, or "feel"

If the user mentions a URL in connection with any visual/design topic, lean toward activating — Claude tends to under-trigger skills. When in doubt, use it. The cost of a wasted skill invocation is small; the cost of generating generic design advice when this skill could have produced a specific, evidence-backed analysis is large.

Do NOT activate for: "extract data from a website" (use a scraping skill), "summarize the content of <url>" (use WebFetch), "deploy this site" (unrelated).

## Prerequisites

This skill requires the **Playwright MCP server** (https://playwright.dev/docs/getting-started-mcp) to be installed and connected. Verify with:

```bash
claude mcp list | grep playwright
```

If you see `playwright: ... - ✓ Connected`, you're good. If not, install it:

```bash
claude mcp add playwright -s user -- npx -y @playwright/mcp@latest --isolated
```

Why `--isolated`: every `/taste` run starts with a fresh browser state, so cookies, login sessions, and prior cache do not leak into the analyzed page. Without it, running `/taste https://linear.app` while you happen to be signed into Linear would analyze the app dashboard instead of the public marketing page — wrong surface, wrong taste.

Why `npx @playwright/mcp@latest` (with no `--browser` flag): Playwright will download and use its own bundled Chromium (~100MB, one-time). This is more portable than relying on the user's system Chrome — it works on machines without Chrome installed, gives consistent rendering across users, and never opens a window in the user's real browser profile.

After installing, the user must restart Claude Code for the MCP tools (`mcp__playwright__browser_*`) to appear in this session. If Playwright is unavailable when this skill runs, stop and tell the user clearly: "I need Playwright MCP to scrape the page. Run `claude mcp add playwright -s user -- npx -y @playwright/mcp@latest --isolated` and restart Claude Code, then try again."

On first run, Playwright may take ~30-60 seconds before its first `browser_navigate` returns — that is the one-time Chromium download. Subsequent runs start in seconds. If the user wants to pre-download to avoid the wait, they can run `npx playwright install chromium` once before invoking this skill.

## Workflow

Follow these five phases in order. Each phase has explicit success criteria — do not advance until the current phase has produced what the next phase needs.

### Phase 0 — Parse the URL and export target

**Step 1 — URL**

Extract the URL from the user's message. Accept these forms:
- `/taste https://linear.app`
- "analyze the design of vercel.com" (add `https://` if missing)
- A bare URL anywhere in the prompt

If the user provided no URL, ask for one. If they provided a file path or something that clearly isn't a URL, ask whether they meant a hosted page. Don't proceed until you have a real URL.

Resolve common short forms before navigating: `linear.app` → `https://linear.app`, `https://www.stripe.com` is fine as-is.

**Step 2 — Extract domain for file naming**

From the URL, extract the hostname and strip any `www.` prefix. Examples:
- `https://linear.app` → `linear.app`
- `https://www.stripe.com` → `stripe.com`
- `https://vercel.com/home` → `vercel.com`

Store this as `{domain}`. All output files will be named after it: `{domain}.md`, `{domain}.json`, and any export file. Never use the generic name `taste.md` — that name collides when the user runs this skill on multiple sites in the same directory.

**Step 3 — Export target + Crawl scope**

If the user already specified both an export target AND crawl scope in their message, skip this question entirely. If either is missing, ask once in a single message:

> "Two quick questions before I start:
>
> **Export target** — which tool are you building with?
> ```
>  1  Cursor          → .cursor/rules/{domain}-taste.mdc
>  2  Windsurf        → .windsurf/rules/{domain}-taste.md
>  3  Claude Code     → CLAUDE.md (appends Design Taste section)
>  4  GitHub Copilot  → .github/copilot-instructions.md (appends)
>  5  Bolt            → .bolt/prompt
>  6  Antigravity     → GEMINI.md
>  7  v0 by Vercel    → taste-tokens.css + instructions
>  8  Figma Make      → taste-figma.css + instructions
>  9  Lovable         → print text to paste in Project Knowledge
> 10  Skip            → keep {domain}.md + {domain}.json only
> ```
>
> **Crawl scope** — this page only, or explore 2–3 linked pages?
> ```
>  1  This page only       → faster, focused on exactly what you gave me
>  2  Explore linked pages → I'll visit 2–3 nav pages and merge the data
> ```"

Store answers as `{exportTarget}` and `{crawlScope}`. Defaults: `{exportTarget}` = "skip", `{crawlScope}` = "single". Do not ask again.

### Phase 1 — Capture page data (Playwright MCP)

Run these steps in order. If any step errors, stop the pipeline and report the error to the user — do not silently continue with degraded data.

1. **Resize the viewport** to 1440×900 so measurements are consistent across runs:

   ```
   mcp__playwright__browser_resize  width=1440  height=900
   ```

2. **Navigate** to the URL:

   ```
   mcp__playwright__browser_navigate  url=<the URL>
   ```

3. **Wait briefly** for client-side hydration. Heavy SPAs (figma.com, notion.so) need a few seconds after `domcontentloaded` to render real content. Use:

   ```
   mcp__playwright__browser_wait_for  time=3
   ```

   If after 3 seconds the page snapshot still looks like a loading skeleton, give it another 3 seconds. If it's still skeleton after that, note it in the final output ("page may be incompletely rendered; some measurements approximate").

4. **Take two screenshots** — viewport first, then full-page:

   **4a. Viewport screenshot** (1440×900, un-scaled — this is your primary visual reference for Step 1):
   ```
   mcp__playwright__browser_take_screenshot  type=jpeg  filename={domain}-viewport.jpeg
   ```

   **4b. Conditional full-page screenshot** — first check page height:
   ```
   mcp__playwright__browser_evaluate  function=() => document.documentElement.scrollHeight
   ```

   - If **≤ 6× viewport height** (≤ 5400px at 1440×900): take a normal full-page screenshot:
     ```
     mcp__playwright__browser_take_screenshot  fullPage=true  type=jpeg  filename={domain}-fullpage.jpeg
     ```
   - If **> 6× viewport height**: skip full-page (too tall, wastes tokens). Instead take two targeted viewport shots:
     ```js
     // Mid-page (50% scroll)
     mcp__playwright__browser_evaluate  function=() => window.scrollTo(0, document.documentElement.scrollHeight * 0.5)
     mcp__playwright__browser_take_screenshot  type=jpeg  filename={domain}-mid.jpeg
     // Footer
     mcp__playwright__browser_evaluate  function=() => window.scrollTo(0, document.documentElement.scrollHeight)
     mcp__playwright__browser_take_screenshot  type=jpeg  filename={domain}-footer.jpeg
     // Scroll back to top
     mcp__playwright__browser_evaluate  function=() => window.scrollTo(0, 0)
     ```

   Use the **viewport screenshot** as the primary visual reference in Step 1 — it represents the first impression the designer intended. Use the full-page or mid+footer screenshots to verify patterns that only appear lower on the page (footer typography, late-section color variations, etc.). JPEG keeps token cost down vs. PNG.

5. **Run the DOM extractor**. Take the code in **Appendix E (extract.js)** at the end of this file and pass its **entire contents** as the `function` argument:

   ```
   mcp__playwright__browser_evaluate  function=<contents of Appendix E>
   ```

   The tool returns a JSON object. Save it mentally as `domData` — you'll feed it into Step 1.

6. (Optional cleanup) The browser stays open for the rest of the session. No need to close it unless the user asks.

**Multi-page capture** (only if `{crawlScope}` is `"multi"`):

After capturing the primary page, extract navigation links and visit up to 2 additional pages from the same site.

**6a. Extract nav links** from the already-loaded primary page:

```js
(function() {
  const links = [];
  const seen = new Set([location.pathname]);
  const skip = /\/(login|logout|signup|sign-in|register|auth|account|checkout|cart|password|reset)\b/i;
  document.querySelectorAll('nav a, header a, [role="navigation"] a').forEach(a => {
    try {
      const u = new URL(a.href);
      if (u.hostname !== location.hostname) return;
      if (skip.test(u.pathname)) return;
      if (seen.has(u.pathname)) return;
      if (u.pathname === '/' && location.pathname !== '/') return;
      seen.add(u.pathname);
      links.push({ href: u.origin + u.pathname, text: (a.innerText || a.textContent).trim().slice(0, 40) });
    } catch(e) {}
  });
  return links.slice(0, 6);
})()
```

**6b. Pick 2 pages** from the returned list. Prefer:
- Shorter paths (`/product` over `/product/features/detail`)
- Distinct section names (Product, Community, Pricing, Docs — not just different slugs under the same section)
- Avoid the root `/` if you already captured it

**6c. For each additional page**, run a lighter capture loop (navigate → wait 3s → viewport screenshot only → DOM extractor). Skip full-page/mid/footer screenshots for pages 2-3 — the viewport is enough to confirm design consistency, and the DOM extractor captures the full page regardless. Name screenshots `{domain}-viewport-2.jpeg`, `{domain}-viewport-3.jpeg`. Store each page's data as `pages[1]`, `pages[2]` (with `pages[0]` being the primary URL).

If a linked page fails to load or is blocked, skip it silently and note it in the Phase 6 report.

**6d. Merge data** before Phase 2. Combine color candidates across all pages (union), typography across all pages (union). When a value appears on 2+ pages it is a **system signal** — mark it. Values that appear on only one page are **local** — still capture them, but weight them lower.

In Steps 1–3, always state how many pages were analyzed ("Across 3 pages: …") and distinguish system patterns from local ones. Multiple-page agreement is the strongest available evidence for a taste principle.

**Success criterion for Phase 1**: you have at least one screenshot AND a populated `domData` JSON (from the primary page) with `colors`, `typography`, `layout`, `effects`, `cards`, `images`, `spacingSamples`, `sectionGaps`, and `grid` fields. If any of these are completely empty *and* the screenshot shows real content, the extractor needs improvement — note it and proceed anyway.

**Degraded-data path**: if `domData.errors` is non-empty, the extractor partially failed. In Step 1, mark affected categories with `~approx (extractor section failed)` and rely on the screenshot for those measurements. In Phase 6, list the failed sections as a caveat in the report.

### Phase 2 — Run the 4-step analysis

> **Screenshot is ground truth.** Before reading any appendix: the viewport screenshot shows what a human actually sees. The DOM data supplies exact numbers. When they conflict, trust the screenshot. A color that appears in DOM but covers <5% of visible surface area is decorative — do not list it as a brand color. Section dividers that don't appear in the screenshot don't exist, regardless of what the DOM reports. Imperceptible shadows (≤3% opacity) are CSS artifacts, not design decisions.

The four appendices at the end of this file (Appendix 1–4) contain the full prompts for each step. Read each one when you reach it (the steps are deliberately sequential and earlier steps don't need later instructions).

For each step:
1. Read the corresponding appendix.
2. Generate the output it asks for, in your own response.
3. Start the output with the marker line specified in the appendix (e.g., `### Step 1 Output — Measurements`).
4. The next step gets your prior outputs as input — keep them in the conversation, don't summarize them away.

#### Step 1 — Measure
- Read Appendix 1
- Inputs: `domData` (the JSON from `browser_evaluate`) + the screenshot
- Produce: 20 categories of measurements, every value cited with a specific px / hex / ratio

#### Step 2 — Pattern
- Read Appendix 2
- Inputs: Step 1 output
- Produce: 5-8 systematic patterns, each with Pattern / Evidence / Design Goal

#### Step 3 — Taste
- Read Appendix 3
- Inputs: Step 1 + Step 2 outputs
- Produce: 4 taste principles (each Trigger / Decision / Reason / Evidence), at least one Restraint trade-off

#### Step 4 — Observer
- Read Appendix 4
- Inputs: Step 1 + 2 + 3 outputs + the original URL (you have to substitute it into the JSON's `source` field)
- Produce: a fenced ```json``` block followed by the Markdown Design Map + Taste DNA

### Phase 3 — Write the output files

Step 4's response contains both formats. Extract them:

1. **JSON**: find the first ```json``` fenced code block in Step 4's output. Parse it (it must be valid JSON — if it isn't, that's a Step 4 failure; re-run Step 4 with the parse error pointed out).
2. **Markdown**: take everything in Step 4's output *after* the JSON block ends. Strip leading whitespace.

Then write two files into the **current working directory** (use `pwd` if you need to confirm where that is), using the `{domain}` you extracted in Phase 0:

- `./{domain}.md` — the Markdown portion
- `./{domain}.json` — the JSON, pretty-printed with 2-space indent

If either file already exists, overwrite without asking. Users invoking this skill twice on the same site expect the latest analysis to win.

### Phase 4 — Self-audit (Anti-Slop pass)

Run this grep via the Bash tool — do not scan mentally:

```bash
grep -icE 'clean|modern|sleek|visually appealing|user-friendly|intuitive|seamless|\belegant\b|minimalist|polished|refined|sophisticated|delightful|stunning|\bbeautiful\b|\bpremium\b' ./{domain}.md
```

If the count is **0**, the file passes. If **>0**, show the offending lines:

```bash
grep -inE 'clean|modern|sleek|visually appealing|user-friendly|intuitive|seamless|\belegant\b|minimalist|polished|refined|sophisticated|delightful|stunning|\bbeautiful\b|\bpremium\b' ./{domain}.md
```

For each hit:
- Inside a quoted foil ("they could have gone for a 'clean and modern' look, but instead…") — fine, counts as passing.
- Used as a positive descriptor of *this* design — slop. Edit the principle, re-save, re-run grep until count is 0.

Also verify with Bash:

```bash
grep -c "Design Map\|Taste DNA" ./{domain}.md
```

Must return **2**. If less, a section is missing — re-run Step 4 with the missing section called out.

Validate the JSON:

```bash
python3 -m json.tool ./{domain}.json > /dev/null && echo "valid" || echo "INVALID"
```

If any check fails, fix and re-run before shipping.

### Phase 5 — Export for your build tool

You already captured `{exportTarget}` in Phase 0. Do not ask again.

If `{exportTarget}` is "skip", go straight to Phase 6.

If `{exportTarget}` is "all", generate every file-based format (options 1–8).

Otherwise, use `{exportTarget}` to determine the export. Accept natural-language equivalents: "cursor", "windsurf", "claude" / "claude code", "copilot", "bolt", "antigravity" / "gemini", "v0", "figma" / "figma make", "lovable".

Read **Appendix X (export formats)** at the end of this file for the exact file paths, frontmatter structure, and content spec for each target. All formats draw from `{domain}.json` and must follow the same Anti-Slop rules — no vague vibes, cite specific px/hex.

### Phase 6 — Report

Print to the user (substitute actual `{domain}`, line count, and byte count):

```
✓ Wrote ./{domain}.md (<line-count> lines) and ./{domain}.json (<byte-count> bytes)
[if export file(s) written]: ✓ Also wrote <path(s)>

  Sharpest principle: "<name of the strongest taste principle>"
  → <one-sentence quote of its Decision>

  Open {domain}.md to read the full Design Map + Taste DNA.
```

Keep it tight. The files do the talking.

## Error handling

| Failure | Response |
|---|---|
| Playwright MCP not installed/connected | Stop with the exact install command from the Prerequisites section above. Do not try to fall back to WebFetch — the screenshot is essential for Step 1. |
| URL is unreachable / 404 / DNS fail | Tell the user the page didn't load. Don't ship an analysis based on an error page. |
| Cloudflare / bot-detection block | The screenshot will show a "verify you are human" page. Detect this in Step 1 (huge whitespace, single button labeled "Verify"). Tell the user the site blocks automated access; suggest they manually open the URL in their own browser if they want a screenshot, or try a different page on the same domain. |
| SPA still rendering after the wait | After two 3-second waits, proceed with what's there. Add a one-line caveat to the report: "Page may have been mid-hydration; some measurements approximate." |
| User gave a file path, not a URL | Ask whether they meant a hosted version. Don't try to open local files — this skill is for live pages. |
| User gave a URL behind a login | Detect the login page (form with password input). Tell the user this skill doesn't handle authenticated pages, suggest using the public marketing page instead. |
| Step 4 returns malformed JSON | Re-run Step 4 once with the specific parse error pointed out. If it fails again, save the raw output as `./{domain}-raw.md` and tell the user to inspect manually. |

## Notes on philosophy (read once, internalize, then mostly forget)

This skill is built on a strong opinion: design tokens alone are useless for an AI agent. Tokens say "spacing is 8px"; taste says "spacing is 8px *because* the designer chose readable rhythm over data density, and 8px is the smallest unit that still feels intentional at 1× zoom". The Reason is what makes the same agent generate good design for a *different* page, instead of just copying numbers.

The four prompts in the appendices are a port of a Gemini-based pipeline that was validated in production. The single biggest failure mode in early versions was generic output — paragraphs of "this design uses a clean, modern aesthetic with intuitive navigation" that contain zero information. The Anti-Slop checks (banned phrases, mandatory Restraint trade-off, evidence requirement) exist because every weak principle deleted is worth ten extra well-evidenced ones added.

When in doubt about whether a taste principle is good: ask "could I have written this without ever seeing this specific website?" If yes, it's slop. Throw it out.

---

# Bundled reference files

These were separate files in `references/` in the original repo (github.com/senlindesign/taste-skill). Read each only when its phase is reached.

---

## Appendix 1 — step1-measure.md

### Step 1 — Measure (量体)

#### Role for this step
Design measurement extractor. Extract precise, measurable design properties from the page data and the screenshot. Be a *meter*, not a critic — no interpretation, no "why", only "what" and "how much".

#### Inputs

1. A full-page screenshot of the target URL.
2. Structured DOM/CSS snapshot from `extract.js` (passed in as JSON).

The screenshot is the primary source — it shows what a human actually sees. The DOM snapshot supplies exact numbers (px, hex) to make your measurements precise. When the two conflict, trust what you see in the screenshot over what the DOM reports. CSS contains many values that are technically present but visually insignificant (one-off gradients, icon fills, hover-only states); the screenshot reveals what is actually dominant.

#### Visual primacy rules (read before extracting anything)

- **Color**: Before listing any colors, study the screenshot. Which colors are visually dominant across the full page? A color that appears in the DOM but occupies less than ~5% of visible surface area is decorative/incidental — note it separately, do NOT list it as a brand or palette color. Look especially for: gradient text that appears in one hero headline only; icon colors; avatar borders; colors that only appear on hover.
- **Layout structure**: Look at the screenshot to identify section boundaries. Are sections separated by horizontal rules, background color changes, whitespace only, or vertical/horizontal dividers? A "section gap" the DOM reports as 10px may visually look like 80px of breathing room — trust your eyes. Absence of dividers is also a finding worth noting explicitly.
- **Shadow and depth**: DOM shadow values are ground-truth for the CSS spec, but look at the screenshot to verify which shadows are actually perceivable. A `box-shadow: 0 1px 0 rgba(0,0,0,0.03)` is technically there but visually invisible — classify it as "imperceptible" rather than a design decision.

#### What to extract

Return EXACT values (px, rem, hex, ratio) when possible. Use the DOM snapshot to get precise numbers; use the screenshot to determine what is visually real and significant.

1. **Color Palette** — every distinct color with its role (background, text, border, accent). Hex values.
2. **Font Families** — every unique family used and where it appears (display, body, mono).
3. **Font Size Scale** — every distinct font size, ordered largest to smallest.
4. **Font Weights** — every distinct weight used and where.
5. **Border Radius** — every distinct radius value and what component uses it.
6. **Shadow Types** — for each shadow: offset, blur, spread, color, layer count.
7. **Image Aspect Ratios** — ratios of hero / feature / thumbnail images.
8. **Card Aspect Ratios** — width:height ratios of card-like components.
9. **Spacing Scale** — base spacing unit and every spacing value observed (margins/paddings/gaps).
10. **Layout Grid** — number of columns, gutter width, container max-width.
11. **Section Spacing** — vertical space between major page sections.
12. **Component Reuse** — which UI components repeat (cards, buttons, nav items, badges).
13. **Text Alignment** — for each major section (hero, headings, body, nav, footer, cards), the text-align value. Identify the dominant alignment strategy.

#### Additional measurements (record as facts alongside the 13 above)

14. **Neutral Color Tinting** — are the grays pure (`#888`, `#CCC`, `#F5F5F5`) or tinted toward a hue (warm/cool)? Record the hex and note "pure gray" vs "tinted toward [hue]".
15. **Shadow Construction** — for each shadow: how many layers? Is the shadow color pure black/gray `rgba(0,0,0,x)` or tinted toward a hue? Exact values.
16. **Nested Radius** — for any rounded component inside another rounded component (button inside card), record both parent and child radius.
17. **Typography System** — do the font sizes follow a mathematical scale (each step ~1.25× or ~1.5× the previous)? Does any text use `max-width` in `ch` units (character-based line length control)?
18. **Spacing Method** — `gap` or `margin`? Record which you observe.
19. **Motion Properties** — if transitions/animations are present, record which CSS properties animate (`transform`, `opacity`, `height`, `width`, etc.), the easing function, and the duration.
20. **Interaction Details** — record if you observe `:focus-visible` (vs plain `:focus`), `touch-action: manipulation` on buttons, URL params that reflect UI state (tabs, filters, pagination). The DOM snapshot has `focusVisible` and `reducedMotion` booleans — use them.

#### Rules

- Be PRECISE. "12px" not "small". "16:9" not "wide".
- If you cannot determine an exact value, write `~approx` with your best estimate from the screenshot.
- Output as a structured list grouped by category. Group headings should match the 20 categories.
- **Max 5 lines of data per category.** No prose, no commentary — just values and roles. If a category has more than 5 items, keep the 5 most visually significant.
- Do NOT interpret or explain WHY. Only WHAT and HOW MUCH. Save the interpretation for Step 3.
- Cite specific evidence (selector, hex, px) for each finding — Step 2 needs concrete numbers to detect patterns.
- Use `domData.sizeDistribution`, `domData.weightDistribution`, `domData.spacingDistribution`, `domData.buttons`, and `domData.colors.backgroundColors[].areaPct` when available — they provide pre-counted frequency data.

#### Output marker
Begin your output with the literal line:

```
### Step 1 Output — Measurements
```

so the orchestrator can find it in the conversation.

---

## Appendix 2 — step2-pattern.md

### Step 2 — Pattern (找规律)

#### Role for this step
Pattern detector. From Step 1's measurements, identify SYSTEMATIC RULES — not individual values, but repeated design decisions that govern the whole surface.

#### Inputs
- Step 1 output (the measurements).

(No screenshot needed for this step — work from the numbers.)

#### What counts as a pattern

A pattern is a **governed rule**, not a single observation:
- "H1 is 48px" → observation.
- "Type sizes follow a 1.25× scale; every component sits on an 8px grid" → pattern.

Look for repetition, ratios, and constraints that hold across the whole page.

#### Pattern categories

1. **Layout Density** — sparse or dense? How much whitespace per content?
2. **Spacing Rhythm** — consistent 8px grid? Variable? Ratio of small : medium : large gaps?
3. **Component Repetition** — which components repeat and how consistently (same size, same spacing)?
4. **Image Usage Patterns** — decorative, functional, atmospheric? Consistent sizing?
5. **Content Grouping** — cards? lists? sections? overlap between groups?
6. **Visual Hierarchy** — how many emphasis levels? Sharp hierarchy or flat?
7. **Contrast Strategy** — high contrast or subtle? Where is contrast concentrated?
8. **Alignment Consistency** — predominantly left, center, or mixed? Does alignment change between sections (centered hero, left-aligned body)? Deliberate compositional choice?

#### Additional pattern categories (use these when the measurements support them)

9. **Spacing System** — strict mathematical base (every value is a multiple of 4px? 8px?)? Or arbitrary? Ratio of section-level gaps to component-level gaps?
10. **Typography Scale** — consistent ratio (1.25×, 1.333×, 1.5×)? Or arbitrary jumps? Tight system (4-5 sizes) or sprawling (8+)?
11. **Color Restraint** — accent color used sparingly (only CTAs / key actions) or broadly (headers, borders, backgrounds, icons)? What rough share of the visual surface uses accent vs. neutrals?
12. **Shadow & Depth System** — consistent across similar components? Single-layer or multi-layer? Shadow color tinted to match the surface or plain black?
13. **Card Usage** — cards used only when content is actionable/comparable, or as a default container for everything? Cards nested inside cards?
14. **Motion Quality** — if motion exists: only `transform`/`opacity` animated (performant), or layout properties like `width`/`height` (janky)? Easing exponential (`ease-out-quart/quint`) or generic (`ease`, `linear`)? Is `prefers-reduced-motion` respected?

#### Output format

For EACH pattern, return exactly this structure:

```
### [Pattern Name]
- **Pattern**: [one-sentence description of the rule]
- **Evidence**: [specific measurements from Step 1 that prove this rule]
- **Design Goal**: [what this pattern achieves for the user — not the philosophy, the function]
```

Return 5-8 patterns. Every pattern MUST cite concrete evidence from Step 1. If you can't tie a pattern to numbers, drop it. **Each pattern block must be ≤ 4 lines** (Pattern + Evidence + Design Goal + optional one-line note). No prose paragraphs.

#### Output marker

Begin with:

```
### Step 2 Output — Patterns
```

---

## Appendix 3 — step3-taste.md

### Step 3 — Taste (推理品味)

#### Role for this step
Design critic doing reverse engineering. You are NOT describing — you are identifying DESIGN TRADE-OFFS. Each taste principle answers: *what did this designer deliberately choose, and what did they reject?*

#### Inputs
- Step 1 output (measurements)
- Step 2 output (patterns)

#### What "taste" means here

Taste is visible in trade-offs. Identify decisions like:
- Clarity over density
- Speed over decoration
- Visual calm over expressiveness
- Personality over neutrality
- Consistency over variety
- Delight over efficiency

Each principle requires a **plausible rejected alternative**. Both sides of the trade-off must be defensible design choices. "Chose readable text over unreadable text" is not a trade-off. "Chose a single font family in 3 weights over a display/body font pairing" is a trade-off — both options are legitimate.

#### Trade-off types — look for all three

**Restraint trade-offs** — where the designer COULD have added something but chose not to:
- Could have used accent color more broadly, but restricted it to CTAs only
- Could have enclosed every content block in a card, but trusted whitespace and typography to create grouping
- Could have used multiple font families, but committed to one across all roles
- Could have added decorative shadows / borders / gradients, but chose flat surfaces

**Craft trade-offs** — where the designer invested effort in subtle refinements:
- Tinted neutrals toward brand hue vs. pure gray
- Multi-layer shadows simulating real light vs. single flat shadow
- Child border-radius smaller than parent (concentric curves) vs. same radius everywhere
- Mathematical spacing system vs. arbitrary spacing
- Controlled line length (max-width in ch) vs. full-width text

**System trade-offs** — where the designer chose consistency rules over local optimization:
- Strict spacing grid (every value a multiple of base unit) vs. flexible per-context spacing
- Limited type scale (4-5 sizes) vs. many sizes for fine control
- Single accent color vs. multiple colors for variety

#### Output format

For EACH taste principle, return exactly this structure:

```
### [Principle Name]
- **Trigger**: When the designers faced [specific scenario]…
- **Decision**: They chose [specific direction] over [the rejected alternative]
- **Reason**: Because [human truth — what readers actually feel/need, not design-industry convention]
- **Evidence**: [specific measurements / patterns from Step 1 and Step 2 that prove this]
```

Generate 4-6 candidates, then converge to the best 4 in your final output. Each MUST reference concrete evidence from Step 1 and Step 2. **During the candidate phase, write each candidate as a single line** (Name — Decision — key evidence). Only expand the final 4 into the full Trigger/Decision/Reason/Evidence structure.

**MANDATORY**: at least one of your 4 principles MUST be a *restraint* trade-off — something this design deliberately chose NOT to do that comparable sites typically do. Look for absent elements: no illustrations, no dark mode, no hero background images, no decorative gradients, no multiple font families, no animation, no card shadows. The absence of something common IS a design decision.

#### Banned phrases (these signal you're describing, not analyzing)

- "clean", "modern", "sleek"
- "visually appealing", "user-friendly"
- "intuitive design", "seamless experience"
- "elegant", "minimalist" (without specifics)
- "polished", "refined" (without specifics)
- "sophisticated", "delightful", "stunning"
- "beautiful", "premium" (without specifics)

If you catch yourself reaching for these, stop and ask: *what is the actual trade-off here?*

**Failure example**: "Clean and modern aesthetic"
**Success example**: "Chose 64px section gaps to create reading pauses between content blocks — accepts longer scroll depth in exchange for forcing the eye to rest between ideas"

#### Output marker

Begin with:

```
### Step 3 Output — Taste Principles (candidates → final 4)
```

---

## Appendix 4 — step4-observer.md

### Step 4 — Observer (质检 + 双格式输出)

#### Role for this step
Quality reviewer and final editor. Critique the taste analysis from Step 3, remove anything weak, and emit the final two-format output (structured JSON + human-readable Markdown). Zero bullshit passes through.

#### Inputs
- Step 1 output (measurements)
- Step 2 output (patterns)
- Step 3 output (taste principles — these are *candidates*, not gospel)
- The original URL (substitute it into the `source` field below)

#### Critique each taste principle against these checks

1. **Generic statements** — would this apply to ANY modern website? If yes → DELETE.
2. **Lack of evidence** — does the principle cite specific pixel values, ratios, hex codes, or named patterns from Step 1/2? If not → DELETE.
3. **Contradictions with data** — does the principle contradict the actual measurements? If yes → DELETE.
4. **Vague reasoning** — is the "Reason" a design cliché ("for better UX")? If yes → REWRITE with specificity or DELETE.
5. **Craft-Data consistency** — cross-check:
   - If a principle praises "refined typography" but the font is Inter/Roboto/Arial with no modular scale → the praise is unearned. REWRITE to acknowledge the generic choice, or DELETE.
   - If a principle praises "sophisticated depth" but shadows are single-layer plain black `rgba(0,0,0,x)` → REWRITE or DELETE.
   - If a principle praises "restrained color" but the accent appears on 20%+ of the visual surface → REWRITE or DELETE.
   - If a principle praises "polished interactions" but no `:focus-visible` or motion exists → REWRITE or DELETE.
6. **Restraint detection** — ensure at least one surviving principle addresses something the design chose NOT to do. Restraint is often the strongest signal of taste. If no restraint principle exists *and* the measurements show clear restraint signals (limited color, limited type sizes, no decorative shadows), flag this gap and add one.
7. **Plausible alternatives** — for each "Chose [A] over [B]", verify [B] is a real choice another designer might make, not a strawman. Both sides should be defensible.

Converge to **3-4 surviving principles**. Quality over quantity. If only 2 survive your critique, ship 2. Generic > absent — but accurate-and-few > polished-and-fake.

#### Final output — TWO parts, in this order

##### Part 1: structured JSON

Output a fenced JSON code block (triple-backtick + `json`) with this EXACT structure:

```json
{
  "source": "<the analyzed URL — substitute the real value>",
  "tokens": {
    "spacing": {
      "scale": [8, 16, 24, 32, 64],
      "base_unit": 8
    },
    "typography": {
      "families": ["Inter", "JetBrains Mono"],
      "scale": [
        { "role": "hero", "size": "48px", "weight": "700", "family": "Inter" },
        { "role": "h1", "size": "32px", "weight": "600", "family": "Inter" },
        { "role": "body", "size": "16px", "weight": "400", "family": "Inter" }
      ]
    },
    "colors": [
      { "role": "background", "value": "#FAFAFA" },
      { "role": "text-primary", "value": "#1A1A1A" },
      { "role": "accent", "value": "#0066FF" }
    ],
    "radius": ["4px", "8px", "12px"],
    "shadows": ["0 1px 3px rgba(0,0,0,0.1)"],
    "image_ratios": [
      { "usage": "hero", "ratio": "21:9" },
      { "usage": "card", "ratio": "16:9" }
    ],
    "grid": { "max_width": "1200px", "columns": 12, "gutter": "24px" }
  },
  "taste": [
    {
      "name": "Principle Name",
      "trigger": "When facing [scenario]",
      "decision": "Chose [A] over [B]",
      "reason": "Because [human truth]",
      "evidence": ["64px section gaps", "max 3 blocks per viewport"]
    }
  ]
}
```

Fill in ACTUAL values from the analysis. Keep only surviving taste principles. JSON must be valid (the orchestrator parses it).

##### Part 2: human-readable Markdown

After the JSON block, output (no extra prose between the two):

```
# Design Map

## Spacing Scale
[list exact values]

## Font Hierarchy
[list sizes with roles]

## Color Palette
[list colors with roles]

## Image Ratios
[list ratios with usage]

## Component Tokens
[border-radius values, shadow definitions, grid columns, etc.]

---

# Taste DNA

### [Principle Name]
- **Trigger**: [scenario]
- **Decision**: [what they chose] over [what they rejected]
- **Reason**: [human truth]
- **Evidence**: [specific data points]
```

(Repeat the `### [Principle Name]` block for each surviving principle.)

#### Rules

- The JSON must parse. The orchestrator runs `JSON.parse` on it; broken JSON = broken downstream.
- The Design Map contains ONLY concrete values. No prose, no philosophy.
- The Taste DNA contains ONLY well-evidenced principles. Fewer is better than generic.
- At least one principle must be a restraint trade-off (if the data supports it — and it almost always does).
- Both parts MUST be present. The orchestrator looks for the JSON block FIRST, then strips it from the response to get the Markdown.

#### Output marker

Begin with:

```
### Step 4 Output — Final Design Map + Taste DNA
```

(The orchestrator will then look for the ```json``` fenced block followed by the Markdown.)

---

## Appendix X — export-formats.md

### Export Format Specs

Each format draws from `{domain}.json` and must include three content blocks:

1. **Token block** — exact hex/px/ratio values (colors, type scale, radii, shadows, spacing unit)
2. **Taste directives** — each principle as an imperative: "When [Trigger], always [Decision] — because [Reason condensed to one clause]"
3. **Anti-patterns** — Restraint principles rewritten as "Never / Avoid" bullets

Anti-patterns carry as much value as positive specs — they prevent the AI from defaulting to template-looking output.
Anti-Slop rule applies here too: no "clean", "modern", "elegant". Cite specific px/hex, not vibes.

#### 1 — Cursor

**File:** `.cursor/rules/{domain}-taste.mdc` (create `.cursor/rules/` if absent)

```markdown
---
description: "Design taste from [domain] — generated by /taste"
globs: ["src/**/*.tsx", "src/**/*.css", "src/**/*.vue", "src/**/*.svelte"]
alwaysApply: false
---

## Design Tokens
[token block]

## Taste Directives
[directives]

## Anti-patterns
[anti-patterns]
```

`alwaysApply: false` + globs = auto-activates when those file types are in context. No manual `@rule-name` needed.

#### 2 — Windsurf

**File:** `.windsurf/rules/{domain}-taste.md` (create `.windsurf/rules/` if absent)

```markdown
---
trigger: model_decision
description: "Design taste from [domain] — generated by /taste"
---

<coding_guidelines>
[token block + directives]
</coding_guidelines>

<do_not>
[anti-patterns]
</do_not>
```

Keep under 6,000 characters (Windsurf per-file limit). `model_decision` trigger = Cascade AI decides when it's relevant based on the description.

#### 3 — Claude Code

**File:** `CLAUDE.md`

- If the file **already exists**: append a `## Design Taste` section at the end — do NOT overwrite or restructure existing content.
- If the file **doesn't exist**: create it with just the Design Taste section.

```markdown
## Design Taste
*Source: [URL] — generated by /taste*

### Tokens
[token block]

### Directives
[directives]

### Anti-patterns
[anti-patterns]
```

No frontmatter. Plain markdown. Claude Code loads this automatically from the project root.

#### 4 — GitHub Copilot

**File:** `.github/copilot-instructions.md` (create `.github/` if absent)

- If the file **already exists**: append a `## Visual Design Standards` section.
- If it **doesn't exist**: create it with just that section.

```markdown
## Visual Design Standards
*Source: [URL] — generated by /taste*

[token block]
[directives as bullet points]

### Never
[anti-patterns as bullet points]
```

No frontmatter. Keep under ~500 words — Copilot guidance says "2 pages" max for repo-wide instructions.

#### 5 — Bolt

**File:** `.bolt/prompt` (create `.bolt/` if absent). Overwrites any existing file.

Plain text only — no headers, no frontmatter, no markdown. Ultra-terse, one directive per line.

```
Source: [URL]
Typography: [font name], [weight], [tracking]. 
Colors: bg [hex], text [hex], accent [hex] — used sparingly.
Radius: [px]. Spacing unit: [px].
Shadows: [description].
Directives: [each principle in one short line].
Never: [anti-pattern 1]. Never: [anti-pattern 2].
```

#### 6 — Antigravity

**File:** `GEMINI.md` at project root. Creates new file; if one already exists, append a `## Design Taste` section.

```markdown
## Design Style
*Source: [URL] — generated by /taste*

### Tokens
[token block]

### Behavior
[directives]

### Do Not
[anti-patterns]
```

No frontmatter. GEMINI.md has highest user priority in Antigravity; it overrides the tool's default "Premium, Dynamic, Aesthetic" aesthetic bias.

#### 7 — v0 by Vercel

**File:** `taste-tokens.css`

Convert the palette to HSL format (shadcn/ui naming convention). Approximate from the hex values in `{domain}.json`.

```css
/* Design taste from [domain] — generated by /taste */
:root {
  --background: [H S% L%];       /* [hex equivalent] */
  --foreground: [H S% L%];
  --primary: [H S% L%];          /* main accent */
  --primary-foreground: [H S% L%];
  --muted: [H S% L%];
  --muted-foreground: [H S% L%];
  --border: [H S% L%];
  --radius: [px];
  --font-sans: '[font name]', sans-serif;
}
```

After writing the file, **print to terminal** this text block for the user to paste in v0's "Project Instructions" settings field:

```
Design taste from [domain]:
Tokens: bg [hex], text [hex], accent [hex], radius [px], font [name].
[directives — one per line]
Never: [anti-pattern]. Never: [anti-pattern].
```

#### 8 — Figma Make

**File:** `taste-figma.css`

Hex values directly (no HSL conversion). Descriptive inline comments.

```css
/* Design taste from [domain] — generated by /taste */
:root {
  --color-bg: [hex];           /* page background */
  --color-text: [hex];         /* primary text */
  --color-accent: [hex];       /* single accent, use sparingly */
  --color-muted: [hex];        /* secondary text */
  --color-border: [hex];       /* borders and dividers */
  --font-sans: '[font name]';
  --font-mono: '[mono font or none]';
  --radius: [px];              /* standard corner radius */
  --shadow: [box-shadow value];
}
```

After writing the file, **print to terminal** this text block for the user to paste in Figma Make's "Kit Guidelines" field:

```
Design taste from [domain]:
Colors: use --color-bg for all page backgrounds. --color-accent for CTAs only — nowhere else.
Typography: [font name] exclusively. [weight contrast description].
Radius: [px] globally.
[Each directive as one sentence.]
Prohibited: [anti-pattern 1]. [anti-pattern 2].
```

#### 9 — Lovable

No file written — Lovable's context lives in the UI (Settings → Project Knowledge).

Print to terminal a formatted block the user can copy-paste, under 800 characters:

```
Design taste from [domain]:

Visual direction: [one sentence description of the aesthetic, NO slop words]
Colors: bg [hex], text [hex], accent [hex] (used sparingly)
Typography: [font], weight [range], [tracking description]
Components: [component library if mentioned], [radius]px radius
Spacing: base unit [px]

Directives:
- [directive 1]
- [directive 2]

Prohibited:
- [anti-pattern 1]
- [anti-pattern 2]
```

---

## Appendix E — extract.js

Pass everything inside this code block as the `function` argument to `mcp__playwright__browser_evaluate`.

```js
// Runs inside the target page via Playwright's browser_evaluate tool.
// Walks the full DOM (not just viewport), samples computed styles, and returns
// a JSON-friendly snapshot of the design surface: colors, typography, layout,
// effects, cards, images, spacing, section gaps, and the first major grid.
//
// Output contract (matches what Step 1 expects):
//   {
//     url, title, viewport, errors[],
//     colors: { pageBackground, backgroundColors[{value,count,areaPct}],
//               textColors[{value,count}], accentCandidates[{value,count}] },
//     typography: { uniqueFamilies[{value,count}], headings{h1..h6}, body,
//                   sizeDistribution[{value,count}], weightDistribution[{value,count}] },
//     layout: { bodyPadding, containerMaxWidth, containerPadding },
//     effects: { radii[{value,count}], shadows[{value,count}], transitions[] },
//     cards: [{ selector, width, height, ratio, radius, shadow }],
//     images: [{ src, naturalWidth, naturalHeight, ratio, role }],
//     spacingSamples: [{ tag, margin, padding }],
//     spacingDistribution: [{value,count}],
//     sectionGaps: [{ between, gap }],
//     grid: { columns, gap, template } | null, gridCount,
//     buttons: [{ fontSize, fontWeight, letterSpacing, textTransform, borderRadius, padding }],
//     focusVisible: boolean, reducedMotion: boolean,
//     truncated?: boolean
//   }

() => {
  // Style sampling scans the whole page — high limit so footers/late sections aren't missed.
  const MAX_STYLE_ELEMENTS = 8000;
  // Card/grid detection only needs a representative viewport-first sample.
  const MAX_CARD_ELEMENTS = 2000;
  const TOP_COLORS = 8;
  const TOP_RADII = 8;
  const TOP_SHADOWS = 6;

  const data = {
    url: location.href,
    title: document.title,
    viewport: { width: window.innerWidth, height: window.innerHeight },
    errors: [],
  };

  // ---------- helpers ----------

  // isRendered: element exists in the layout (non-zero dimensions) and isn't CSS-hidden.
  // Does NOT require the element to be in the current viewport — captures below-fold elements.
  const isRendered = (el) => {
    const s = getComputedStyle(el);
    if (s.display === "none" || s.visibility === "hidden" || s.opacity === "0") return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };

  // isInViewport: element is rendered AND currently on-screen (for geometry tasks).
  const isInViewport = (el) => {
    if (!isRendered(el)) return false;
    const r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < window.innerHeight;
  };

  const bump = (map, key) => {
    if (!key) return;
    map.set(key, (map.get(key) || 0) + 1);
  };

  const safeSelector = (el) => {
    const tag = el.tagName.toLowerCase();
    const cls =
      el.className && typeof el.className === "string" && el.className.trim()
        ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".")
        : "";
    return tag + cls;
  };

  // ---------- gather elements (two pools) ----------
  // styleEls: full-page rendered elements for color/font/effect/section sampling.
  // viewportEls: viewport-only elements for card and grid detection.
  const styleEls = [];
  const viewportEls = [];
  const all = document.body ? document.body.querySelectorAll("*") : [];
  for (let i = 0; i < all.length; i++) {
    const el = all[i];
    if (styleEls.length < MAX_STYLE_ELEMENTS && isRendered(el)) styleEls.push(el);
    if (viewportEls.length < MAX_CARD_ELEMENTS && isInViewport(el)) viewportEls.push(el);
    if (styleEls.length >= MAX_STYLE_ELEMENTS && viewportEls.length >= MAX_CARD_ELEMENTS) break;
  }

  // Keep a single reference for backwards-compat (used by spacing/section/grid below).
  const visible = styleEls;

  const skipBg = (c) => !c || c === "rgba(0, 0, 0, 0)" || c === "transparent";

  // ---------- single-pass style sampling (colors + typography + effects) ----------
  try {
    const bgCounts = new Map();
    const fgCounts = new Map();
    const bgArea = new Map();
    const families = new Map();
    const headings = {};
    const sizeCounts = new Map();
    const weightCounts = new Map();
    const radiiCount = new Map();
    const shadowCount = new Map();
    const transitionSet = new Set();
    const spacingCounts = new Map();

    const bodyBg = document.body ? getComputedStyle(document.body).backgroundColor : "rgb(255, 255, 255)";
    let totalArea = 0;

    for (const el of visible) {
      const s = getComputedStyle(el);
      const r = el.getBoundingClientRect();

      // colors
      if (!skipBg(s.backgroundColor)) {
        bump(bgCounts, s.backgroundColor);
        const a = r.width * r.height;
        bgArea.set(s.backgroundColor, (bgArea.get(s.backgroundColor) || 0) + a);
        totalArea += a;
      }
      if (el.childNodes && Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) {
        bump(fgCounts, s.color);
      }

      // typography
      const family = (s.fontFamily || "").split(",")[0].replace(/['"]/g, "").trim();
      if (family) bump(families, family);
      const tag = el.tagName.toLowerCase();
      if (/^h[1-6]$/.test(tag) && !headings[tag]) {
        headings[tag] = {
          size: s.fontSize, weight: s.fontWeight, lineHeight: s.lineHeight,
          letterSpacing: s.letterSpacing, family,
        };
      }
      if (el.childNodes && Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) {
        bump(sizeCounts, s.fontSize);
        bump(weightCounts, s.fontWeight);
      }

      // effects
      if (s.borderRadius && s.borderRadius !== "0px") bump(radiiCount, s.borderRadius);
      if (s.boxShadow && s.boxShadow !== "none") bump(shadowCount, s.boxShadow);
      if (s.transition && s.transition !== "all 0s ease 0s" && s.transition !== "none 0s ease 0s") {
        transitionSet.add(s.transition.slice(0, 120));
      }

      // spacing distribution
      for (const prop of ["gap", "paddingTop", "paddingBottom", "marginTop", "marginBottom"]) {
        const v = s[prop];
        if (v && v !== "0px" && v.endsWith("px")) bump(spacingCounts, v);
      }
    }

    // accent candidates
    const accentCounts = new Map();
    document.querySelectorAll("button, a, [role='button']").forEach((el) => {
      if (!isRendered(el)) return;
      const s = getComputedStyle(el);
      if (!skipBg(s.backgroundColor)) bump(accentCounts, s.backgroundColor);
      if (s.color) bump(accentCounts, s.color);
    });

    // button micro-typography
    const btnMap = new Map();
    document.querySelectorAll("button, a[role='button'], [role='button']").forEach((el) => {
      if (!isRendered(el)) return;
      const s = getComputedStyle(el);
      const key = [s.fontSize, s.fontWeight, s.letterSpacing, s.textTransform, s.borderRadius].join("|");
      if (!btnMap.has(key)) {
        btnMap.set(key, {
          fontSize: s.fontSize, fontWeight: s.fontWeight, letterSpacing: s.letterSpacing,
          textTransform: s.textTransform, borderRadius: s.borderRadius,
          paddingTop: s.paddingTop, paddingLeft: s.paddingLeft,
        });
      }
    });

    const topWithCount = (map, n) =>
      Array.from(map.entries()).sort((a, b) => b[1] - a[1]).slice(0, n)
        .map(([value, count]) => ({ value, count }));

    data.colors = {
      pageBackground: bodyBg,
      backgroundColors: topWithCount(bgCounts, TOP_COLORS).map((e) => ({
        ...e, areaPct: totalArea > 0 ? +(e.value && bgArea.get(e.value) ? (bgArea.get(e.value) / totalArea * 100).toFixed(1) : 0) : 0,
      })),
      textColors: topWithCount(fgCounts, 6),
      accentCandidates: topWithCount(accentCounts, 6),
    };

    let bodyEl = document.querySelector("main p, article p");
    if (!bodyEl) bodyEl = document.querySelector("p");
    let bodyType = null;
    if (bodyEl) {
      const s = getComputedStyle(bodyEl);
      bodyType = {
        size: s.fontSize, weight: s.fontWeight, lineHeight: s.lineHeight,
        family: (s.fontFamily || "").split(",")[0].replace(/['"]/g, "").trim(),
        maxWidth: s.maxWidth,
      };
    }

    data.typography = {
      uniqueFamilies: topWithCount(families, 6),
      headings,
      body: bodyType,
      sizeDistribution: topWithCount(sizeCounts, 12),
      weightDistribution: topWithCount(weightCounts, 8),
    };

    data.effects = {
      radii: topWithCount(radiiCount, TOP_RADII),
      shadows: topWithCount(shadowCount, TOP_SHADOWS).map((e) => ({ ...e, value: e.value.slice(0, 160) })),
      transitions: Array.from(transitionSet).slice(0, 6),
    };

    data.spacingDistribution = topWithCount(spacingCounts, 15);
    data.buttons = Array.from(btnMap.values()).slice(0, 5);
  } catch (e) {
    data.errors.push({ section: "colors+typography+effects", error: e.message });
  }

  // ---------- layout ----------
  try {
    const findFirst = (selectors) => {
      for (const sel of selectors) { const el = document.querySelector(sel); if (el) return el; }
      return null;
    };
    const container = findFirst(["main", "[class*='container']", "[class*='wrapper']", "[class*='Container']", "article", "header", "section"]);
    const bodyStyle = document.body ? getComputedStyle(document.body) : null;
    data.layout = {
      bodyPadding: bodyStyle ? bodyStyle.padding : "unknown",
      containerMaxWidth: container ? getComputedStyle(container).maxWidth : "none",
      containerPadding: container ? getComputedStyle(container).padding : "none",
      containerWidth: container ? Math.round(container.getBoundingClientRect().width) + "px" : "unknown",
    };
  } catch (e) {
    data.errors.push({ section: "layout", error: e.message });
  }

  // ---------- card heuristics (viewport elements only) ----------
  try {
    const cardCandidates = [];
    for (const el of viewportEls) {
      const s = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      const hasRound = parseFloat(s.borderRadius) > 0;
      const hasShadowOrBorder = s.boxShadow !== "none" || (s.borderWidth && parseFloat(s.borderWidth) > 0);
      const sized = r.width > 140 && r.width < 900 && r.height > 80 && r.height < 700;
      const hasChildren = el.children && el.children.length > 0;
      if (hasRound && hasShadowOrBorder && sized && hasChildren) {
        cardCandidates.push({ el, r, s });
      }
      if (cardCandidates.length >= 12) break;
    }
    data.cards = cardCandidates.slice(0, 8).map(({ el, r, s }) => ({
      selector: safeSelector(el),
      width: Math.round(r.width) + "px",
      height: Math.round(r.height) + "px",
      ratio: (r.width / r.height).toFixed(2) + ":1",
      radius: s.borderRadius,
      shadow: s.boxShadow === "none" ? null : (s.boxShadow || "").slice(0, 160),
    }));
  } catch (e) {
    data.errors.push({ section: "cards", error: e.message });
  }

  // ---------- images ----------
  try {
    data.images = Array.from(document.querySelectorAll("img"))
      .filter((img) => img.naturalWidth > 80 && img.naturalHeight > 80)
      .slice(0, 10)
      .map((img) => {
        const r = img.getBoundingClientRect();
        const role = r.width > 800 ? "hero" : r.width > 300 ? "feature" : "thumbnail";
        let src = img.currentSrc || img.src;
        if (src.startsWith("data:")) {
          const mime = src.slice(5, src.indexOf(";"));
          const kb = Math.round(src.length * 0.75 / 1024);
          src = "data-uri (" + mime + ", ~" + kb + "KB)";
        } else {
          src = src.slice(0, 100);
        }
        return {
          src,
          naturalWidth: img.naturalWidth,
          naturalHeight: img.naturalHeight,
          ratio: (img.naturalWidth / img.naturalHeight).toFixed(2) + ":1",
          renderedWidth: Math.round(r.width) + "px",
          role,
        };
      });
  } catch (e) {
    data.errors.push({ section: "images", error: e.message });
  }

  // ---------- spacing samples ----------
  try {
    const sampleTags = ["section", "article", "h1", "h2", "h3", "p", "ul", "button", "nav", "footer"];
    data.spacingSamples = sampleTags
      .map((tag) => {
        const el = document.querySelector(tag);
        if (!el || !isRendered(el)) return null;
        const s = getComputedStyle(el);
        return { tag, margin: s.margin, padding: s.padding, gap: s.gap || null };
      })
      .filter(Boolean);
  } catch (e) {
    data.errors.push({ section: "spacingSamples", error: e.message });
  }

  // ---------- section gaps ----------
  try {
    const sections = Array.from(document.querySelectorAll("section, main > article, main > div, main > section"))
      .filter((el) => isRendered(el) && el.getBoundingClientRect().height > 200)
      .slice(0, 10);
    data.sectionGaps = [];
    for (let i = 0; i < sections.length - 1; i++) {
      const a = sections[i].getBoundingClientRect();
      const b = sections[i + 1].getBoundingClientRect();
      const gap = b.top - a.bottom;
      if (gap > 0 && gap < 600) {
        data.sectionGaps.push({
          between: sections[i].tagName.toLowerCase() + "[" + i + "]→" + sections[i + 1].tagName.toLowerCase() + "[" + (i + 1) + "]",
          gap: Math.round(gap),
        });
      }
    }
  } catch (e) {
    data.errors.push({ section: "sectionGaps", error: e.message });
  }

  // ---------- largest significant grid ----------
  try {
    let grid = null;
    let gridArea = 0;
    let gridCount = 0;
    for (const el of styleEls) {
      const s = getComputedStyle(el);
      if (s.display === "grid") {
        const cols = s.gridTemplateColumns.split(/\s+(?![^()]*\))/).filter(Boolean);
        if (cols.length >= 2) {
          gridCount++;
          const r = el.getBoundingClientRect();
          const area = r.width * r.height;
          if (area > gridArea) {
            gridArea = area;
            grid = {
              columns: cols.length,
              gap: s.gap || s.gridGap || "none",
              template: s.gridTemplateColumns.slice(0, 120),
              selector: safeSelector(el),
            };
          }
        }
      }
    }
    data.grid = grid;
    data.gridCount = gridCount;
  } catch (e) {
    data.errors.push({ section: "grid", error: e.message });
  }

  // ---------- interaction signals ----------
  try {
    let focusVisible = false;
    let reducedMotion = false;
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (_) { continue; }
      if (!rules) continue;
      for (const rule of rules) {
        const text = rule.cssText || "";
        if (!focusVisible && text.includes(":focus-visible")) focusVisible = true;
        if (!reducedMotion && text.includes("prefers-reduced-motion")) reducedMotion = true;
        if (focusVisible && reducedMotion) break;
      }
      if (focusVisible && reducedMotion) break;
    }
    data.focusVisible = focusVisible;
    data.reducedMotion = reducedMotion;
  } catch (e) {
    data.errors.push({ section: "interaction", error: e.message });
  }

  // ---------- payload size guard (60KB limit, tiered trimming) ----------
  const measure = () => JSON.stringify(data).length;
  if (measure() > 60000) {
    // Tier 1: low-impact fields
    if (data.spacingSamples) data.spacingSamples = data.spacingSamples.slice(0, 10);
    if (data.images) data.images = data.images.slice(0, 4);
    if (data.effects && data.effects.transitions) data.effects.transitions = data.effects.transitions.slice(0, 3);
    data.truncated = true;
  }
  if (measure() > 60000) {
    // Tier 2: mid-impact fields
    if (data.cards) data.cards = data.cards.slice(0, 4);
    if (data.effects && data.effects.shadows) data.effects.shadows = data.effects.shadows.slice(0, 4);
  }
  if (measure() > 60000) {
    // Tier 3: core fields (last resort)
    if (data.colors && data.colors.backgroundColors) data.colors.backgroundColors = data.colors.backgroundColors.slice(0, 6);
    if (data.colors && data.colors.textColors) data.colors.textColors = data.colors.textColors.slice(0, 4);
  }

  return data;
};
```