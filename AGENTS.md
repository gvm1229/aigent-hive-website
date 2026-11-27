# Project rules

User-editable rules and conventions belong here, outside the Hive markers.

## Purpose

- Marketing site for Aigent Hive (`gvm1229/aigent-hive`, npm `aigent-hive`). Static page built by `python build.py` into `dist/`, deployed by Vercel from `main`.
- Audience: newcomers (show how Hive improves plain Codex, Claude Code and Antigravity) and updaters (show how the latest version improves on earlier ones). Both are shown to every visitor, each with sample conversations.
- Showcase only features that exist in the latest stable Hive. Never showcase removed or in-progress features.
- Plan of record: [`docs/PLAN.md`](docs/PLAN.md).

## Independence from the Hive repository

- This repository has its own light CI only. The Hive repository's branch rules, CI and release gates do not apply here; pushing to `main` is allowed.
- Design, layout, styling and site code live only here, never in `aigent-hive`.
- The Hive repository touches this site only when a Hive version ships or site content must follow a Hive change.
- Hard deployment-independence rule (approved by the user on 2026-11-28):
  - No branch protection or rulesets on `main` of `gvm1229/aigent-hive-website`; direct pushes stay allowed.
  - Vercel must never wait for GitHub checks before deploying (keep Vercel "Deployment Checks" off).
  - CI in this repo only reports (build check, daily npm-content check); it must never block a push, merge or deploy.
  - Design and other changes unrelated to a Hive stable release ship from this repo alone at any time. The Hive repo steps in only to command the content update for a new stable release.

## Every Hive version release

- Update the "What's new" section and its "How recent updates changed the conversation" comparison for the new version, every time. Never bump only the version number.
- Update every other section a new or changed feature affects.

## Design rules

- All design planning and review goes through a Fable 5.2 advisor (separate reviewer).
- Forbidden (AI-slop): rounded cards whose colored top or left accent border curves along the corners; tinted backgrounds (faint colored washes behind sections or cards).
- Accent boxes: small-radius box with a straight full-width top or left accent bar and a left icon with title and description. A solid title bar is only for boxes that need much stronger emphasis.
- Icons: Lucide icons on buttons and wherever they reinforce the text; no meaningless glyphs (for example a bare hexagon). Providers (Codex, Claude Code, Gemini Antigravity and others) use their real colored brand icons.
- Structure references: Apple MacBook Pro display page (upgrade size first, then new features) and its "Mac does that" page (switcher FAQ and benefits of switching).

## Deployment

- Vercel project `aigent-hive-website` (team `gvm1229s-projects`, Hobby). Keep all four deployment retention categories at the shortest value (1 day).
- Only `main` deploys; no preview deployments.

<!-- AIGENT-HIVE:START -->
# Project: aigent-hive-website

Profile: `coding`
- Languages: HTML

## Hive

- Read `.agents/directives/00-project-harness.md` for availability, planning, editing, tests, host ownership, and closure.
- Read `.agents/directives/01-project-knowledge.md` for lookup and the agent-reviewed memory gate.
- Read `.agents/directives/02-project-upgrade.md` for setup, refresh, migration, and rollback.
- Read `.agents/directives/03-session-coordination.md` before automated project edits.
- Read `.agents/directives/04-korean-language.md` before Korean output.
- Interface language: `ko`. Prompt language is a separate current-request choice; default English.
- Setup mode: `expedited`. Preference provenance: `global-inherited`.
- Primary host: `claude`. Owner: `host-native`.
- Preserve user bytes outside Hive markers. The host owns model calls; no provider API or credential access.
- Hive Skills missing on this PC: use the installed user plugin or explicitly select project-local Skills; ordinary work remains available.
<!-- AIGENT-HIVE:END -->
