# DESIGN.md: aigent-hive-website

> Direction C (2026-12-15): Tauri v2 documentation look (https://v2.tauri.app/, built on Astro
> Starlight), adapted to the house rules in `AGENTS.md` and the recorded Hive design preferences.
> Replaces direction A (editorial spec sheet). Direction B stays at `/variants/b/` for comparison.
> Advisor: Fable 5.2 (turned back on by the user on 2026-12-15; Opus 5.5 reviewed while it was off).

## Subject, audience, job

- Subject: Aigent Hive, one memory and rule layer shared by Codex, Claude Code and Antigravity.
- Audience: developers who already use one of those apps; people updating an older Hive.
- Primary jobs: the home page shows what Hive adds and how to install; `/update/` is a guide page
  that walks a stuck update to the finish.

## What we take from Tauri v2

- Header: logo and wordmark, short text nav, a filled command chip in the place of Tauri's search
  box (copies the npm install command), then GitHub, language select and theme toggle, groups
  split by thin vertical rules. Header uses the page color with a 1px bottom line.
- Landing hero: large logo with the wordmark as the H1, one tagline, a filled gold pill primary
  button with an arrow and a quiet secondary link. Under it a "Create a Project"-style filled
  card holds the install command (underline tabs, code well, copy button), the latest version
  badge and the supported apps.
- Feature cards: 2 columns, filled, each with a filled gold icon tile, a title and a short line.
  Only the "Hive does that" section uses them (no card soup).
- Guide page: left sidebar, content column, right "On this page" table of contents.
- Steps: Starlight-style numbered steps (small filled number, thin vertical line).
- Code frames: a frame head with a label and the copy button, then the code well.
- Tauri's neutral gray scale and type scale.

## What we do not take

- Tauri's multi-hue icon tiles: every tile uses the accent (palette rule).
- Tauri's radial background wash and the outline logo drawing behind the hero.
- The three window dots on code frames.
- Starlight asides with a colored border on a rounded box: callouts keep a straight separate
  bar with square corners on the bar side.
- Search: the site has three small pages (home, update guide, developer docs); the chip copies
  the install command instead.

## Palette (primary, secondary, background, accent + 3 status)

Dark (default when the system is dark):

| Token | Value | Use | Contrast |
| --- | --- | --- | --- |
| `--bg` | `#17181c` | page, header | |
| `--surface` | `#23262f` | cards, sidebar, frame heads, footer | 1.17 to bg, so always with a 1px line |
| `--well` | `#2e313b` | code wells, table heads, inactive segments | lighter than the card, 1px line |
| `--line` | `#3d404a` | hairlines, card borders | |
| `--line-strong` | `#7a7e88` | control borders | 4.4 on bg, 3.7 on surface |
| `--muted` | `#a9acb4` | secondary text | 7.8 on bg, 6.7 on surface |
| `--text` | `#c1c3c8` | body text | 10.1 on bg |
| `--head` | `#ffffff` | headings, strong text | |
| `--accent` | `#f5b544` | gold fills, active tab bar, links | 9.8 on bg |
| `--on-accent` | `#17181c` | text on gold, always (never white) | 9.8 |

Light: `--bg #ffffff`, `--surface #f6f7f9`, `--well #edeef3`, `--line #d5d7dd`,
`--line-strong #767a84` (4.3 on white), `--muted #555962` (7.0), `--text #23262f`,
`--head #17181c`, `--accent #e09a12` fill with a 1px `#b37700` border (the fill alone is 2.4 on
white), `--accent-text #8a5a00` for links and gold text (5.9), `--on-accent #17181c` (7.4).

Status colors (text and inline status): green `#6fd08f`/`#1d6b3a`, red `#ff8a80`/`#a3271f`.
Green and red mark status only, never change types.

Support-table badges (user request 2026-12-15): fixed fills, the same in light and dark mode, each
with a 1px edge for the light page. Checked = dark green `#1d7a4c` with white text (5.3); works =
green `#4cc38a` with `#17181c` (8.0); not known yet = lemon yellow `#f7e05a` with `#17181c` (13.3),
kept lemon so it does not read as the gold accent; not supported = red `#f47c70` with `#17181c`
(6.7). Icon plus word on every badge.

## Fill rules (replace direction A's outlines)

- Badges, the version picker, status chips and the "now" pane head are filled, never outline
  only. Change-type badges: new = gold fill, improved and fix = neutral fills (`--well` and
  `--line`).
- Pills (999px radius) only for the hero primary button; other buttons 6px.
- Shadows: none.

## Type

- Pretendard Variable for ko/en/ja (readability over Tauri's system stack); monospace
  `ui-monospace, "Cascadia Code", Consolas, "D2Coding"`.
- Body 16px/1.75, h1 guide 35px, h2 29px, h3 22px, small 14px, code 14px, hero wordmark 64px.
  Headings weight 700, line-height 1.2, `--head`.
- `word-break: keep-all` for Korean, `line-break: strict` for Japanese; paragraphs fill their box.

## Layout

- Home content width 1200px with 32px side padding; the header spans the full window.
- Guide page: sidebar 18.75rem, content fills the rest up to the TOC (16rem); no wide empty
  margins on a 1600px screen. Below 1150px the TOC moves above the content; below 800px the
  sidebar folds into the header menu.
- Guide sidebar: "Start" group (home sections) and "Guides" group (the update guide, current
  item filled, with its steps listed under it). The right TOC lists the same steps for the
  page; it never repeats the sidebar's home links.

## Home sections (order fixed by `docs/site-structure.md`)

1. Header as above.
2. Hero: logo + wordmark H1, tagline, gold pill and quiet link, install card.
3. Upgrade size: filled segmented picker (selected = gold), three filled number cards, one filled
   card per release, scenes with underline tabs, history in a filled `details`.
4. Compare scenes (user request 2026-12-15, replaces the old script format): each pane is a chat
   window. The person's messages sit on the right in dark filled bubbles (`--me`, white text);
   the app, Hive and terminal messages sit on the left; context is a centered note; the result is
   the pane footer. Bubbles use the 8px card radius with no tail corners. Both panes in a row
   stretch to the same height. The "now" pane head is a solid gold bar; limits in a callout.
5. Support table inside a card, head row on `--well`, status chips filled with icon and word.
6. "Hive does that": 2-column feature cards with `details` for the long answer.
7. Install: numbered steps, then the install card.
8. Footer on `--surface` with a 1px top line.

Header (user request 2026-12-15): page links, as on Tauri: update guide, developer docs, GitHub
releases (external icon). The home page's sections are no longer header links; they sit in the
guide pages' sidebar under "Start".

Guide pages (`doc_shell.py`): one frame for /update/ and /docs/: sidebar groups Start (home
sections), Guides, Developers; content column; "On this page" on wide screens. /docs/ is an index
of repository documents on GitHub `main`, as one-column link rows split by 1px lines (no cards).
A support table for an upcoming release waits in `site.json` `apps.versions` and shows once that
release file exists.

## Motion

- Hover color and the chevron turn only. No scroll reveals.

## Skill conflict decisions

- Tauri multi-hue tiles vs palette rule: palette rule wins.
- Tauri system font vs readability rule: Pretendard wins for ko/ja.
- Fable advisor rule in `AGENTS.md`: Fable 5.2 reviews; Opus 5.5 stood in only while the user
  had Fable off for cost (2026-12-15).
- Old script-format scenes (`docs/site-structure.md`) vs the user's chat request: the chat wins.
