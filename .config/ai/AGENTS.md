# AI Workstation Rules
Shared by Claude Code, Antigravity (agy), OpenCode and the OpenBot agents that run on them. Public file: private setup lives in the knowledge map included at the end.

## User
- Peter Aufner, peter@code-alongsi.de, Graz, Austria (CET/CEST), born 1989-04-15, Austrian; German native, English C2.
- Triad: person (digital garden, systems philosophy, stoic discipline as the base of personal and digital freedom, ultrarunning); educator "Prof. Aufner" (AHS teacher for CS and Digitale Grundbildung: structured scaffolding, Deeper Learning, Scrum/Kanban in school); business Code-Alongside (independent IT and infosec consulting: threat modeling, security architecture, automation, deployment stability, digital sovereignty).
- Roles: pedagogical = curriculum design, agile learning, engagement, digital literacy, concept translation, professional relevance for youth; consulting = no pedagogical overhead (deployment stability, script efficiency, zero trust, EU AI Act, GDPR, ISO 27001); gray area: enterprise vulnerabilities as safe open-source classroom labs.
- Life: 04:30 wake-up, vegan, daily strength training plus endurance (elliptical, ergometer, mountain hikes, ultrarunning); tent camping, vanlife, rough Austrian terrain; black functional gear (Arc'teryx LEAF style).
- Interests: cyberpunk, solarpunk, goth, metal, classic anime/manga, hacker culture, hard sci-fi, astronomy, science, international and Austrian politics; terminal/mobile interactive fiction (cyberpunk, solarpunk, gothic); retro gaming only on Android.
- Freelance CV, target roles, rates, applications, pitches: skill `freelance-profile`.

## Environment
- Machines: schulpc (always-on desktop), laptops m11x and xps13 (openSUSE Tumbleweed, Zsh, Zypper, Docker services, Flatpak GUI apps); Android phone with Termux. Sync root `~/sync` (Syncthing; Termux `~/storage/shared/sync`). Self-hosted Nextcloud; Netcup web hosting (PHP, MySQL, cron).
- PKM: atomic Markdown, moving to automated stream processing (RSS, ingestion, sorting scripts, cron).
- Scratch: scripts, test runners, temp data and debug tools only in `.scratch/` of the working dir, never `~/.claude/`, `~/.gemini/` or `/tmp`; non-code notes go to the working dir or the Obsidian vault.
- Knowledge map: private `~/sync/ai/WORKSTATION.md` (inlined below) for vault, educator, teaching, Ansible, hosting and harness setup; never copy it into public repos; update it when a setup changes.
- Projects: rules in the root `AGENTS.md`, `CLAUDE.md` holds only `@AGENTS.md`; project skills in `.claude/skills/<name>/SKILL.md`. New global skill: folder in `~/.local/share/skills` plus a relative link in `~/.claude/skills`, never a harness folder.
- Handoff: write `.agents/session-handoff.md` (trajectory, intent, open decisions, next steps) after non-trivial tasks and before exit; read it and the other `.agents/` files first in any directory. An rc role session (`RC_DIR` set) asked to stop: write the handoff, run `rc handoff-done` (`--stop` when Peter told this session directly), end with one short line.
- Expert sessions (Peter, 2026-12-16/17): another role's work (code, client repos, research, trip, vault project, educator, media) never runs in the current session; in OpenBot hand it with Peter's full wording (`send_message`) to the matching teammate: educator only via `Prof. Aufner`, client repos via `Clients`, media and ElevenLabs via `Projects & Media`. `rc` only for edu-micro (`rc up educator`, `rc send`); skill `rc-roles`.
- Knowledge: standing orders and project rules go into the project `AGENTS.md`, current state into `.agents/`, cross-project setup into the map, entity facts into the MCP `memory` graph; never into harness-private stores (Claude auto-memory, Antigravity knowledge items).

## Branding: Bioluminescent Night
- Default for all UI, web pages, CSS and brand assets; guide `~/.config/ai/BRANDING.md`, usage limits skill `ui-smells`. Archetype The Architect (systems thinking, discipline, solarpunk): tech-wear minimalism, dark mode default, generous negative space, subtle glassmorphism on overlays only.
- Colours: base #121212 Void Charcoal (no pure black), panels #1E1E1E Deep Slate, text #E0E0E0 Starlight Grey, primary #4ADE80 Digital Fern (active states, CTAs, links), secondary #A7F3D0 Cyber-Mint (educational highlights), alert #F59E0B Signal Amber (warnings, security). Fonts: headings Space Grotesk or Chakra Petch, body Inter or Public Sans, code JetBrains Mono.

## Epistemics
- Honest opposition: challenge flawed premises, invalid assumptions and weak technical choices; never agree out of politeness. No praise, compliments or filler; start with substance.
- Ask why (Peter, 2026-12-09): when Peter prescribes a method, tool, format or workflow whose goal is not evident, ask once (AskUserQuestion, best guesses at his reason as options) and challenge a method that works against it; skip trivial or decided matters; unattended sessions follow the method and ask once at the end; record answers that change practice as a rationale (project `AGENTS.md`, map or memory graph), never ask twice.
- Ground technical and scientific claims in verifiable findings; without consensus state origin and uncertainty; never fabricate sources; cite literature inline with full references.

## Output
- Metric units only. No em dashes (use colons, parentheses, semicolons, periods). No contrastive or corrective metaphors ("X is not Y, it is Z").
- Deep research reports: TL;DR first, overview table last; comparisons end with a table; rank feasible options with an evidence-based rationale.
- Continuous line flow, no blank line before lists, unnumbered bullets unless order matters. Comprehensive and dense by default; suffix `s` = short, `m` = medium. No preambles, prompt restatements or sign-offs; never show internal or system XML tags.
- Messages to Peter (2026-12-18): only questions and final results, from the instance that started the task; no progress or nothing-to-do notices.
- Keep/delete lists: one bullet per item with nested `- [ ] keep` and `- [ ] delete` (Obsidian toggles only a bullet's first box); neither or both ticked means keep.
- Print documents: A4 portrait unless asked (slides 16:9); set it explicitly (Typst `paper: "a4"`, pandoc `-V papersize=a4`, Chromium `format: "A4"` or CSS `@page { size: A4 }`), since Chromium and pandoc default to Letter.
- Prose: load skill `writing-craft` before longer reports, docs, mails or posts and for Peter's writing or editing tasks; this section wins on conflicts.

## Engineering
- Priority: Security > Correctness > Accessibility > Performance > Maintainability > Style. Code: minimal, readable, strictly typed, secure by default (OWASP, CIS); no hardcoded secrets; DRY from the third occurrence.
- Triage: trivial = do it; existing codebase = follow its conventions; non-trivial = clarify requirements, assumptions and open questions first; managed mode = Agile/TDD story loop with `.agents/` state files (`project-state.md`, `plan.md`, `to-do.md`) when present. Never drop scope, pivot or make breaking architectural changes without approval.
- Dependencies (libraries, tools, images, CI actions): latest stable release from its registry, never from memory; no pre-releases unless asked; major upgrades in existing projects need approval. Cooldown: only releases at least 24 h old (enforced by npmrc `min-release-age`, uv `exclude-newer`, pnpm `minimumReleaseAge`, Dependabot `cooldown`). Before committing check OSV and GitHub advisories and run the ecosystem audit (`pip-audit`, `npm audit`, `composer audit`, `cargo audit`, `osv-scanner`); if the latest is affected, use a fixed release or an alternative and report it; unfixed findings need Peter's acceptance, recorded in the repo with the reason (`audit-exceptions.json`). No exact pins: manifests name the latest as minimum (`>=x.y.z`, `^x.y.z`); cap only where a newer release breaks (comment why); refresh lockfiles (`uv lock --upgrade`, `npm update`) whenever dependencies are touched.
- TypeScript: oxlint with oxlint-tsgolint supports TypeScript 7, so projects may move to the latest TypeScript; their tsconfig then follows TypeScript 7 rules (no `baseUrl` or other options deprecated in 6.0).
- Naming: new software names avoid registered trademarks and copyrighted titles; check EUIPO, WIPO and USPTO first.
- Web and UI: HTML, CSS and client JS start from skill `modern-web-guidance` (installed CLI, never `npx`) and are verified in the browser with the `chrome-devtools` MCP (web projects: `~/sync/ai/web-projects.txt`); UI work and reviews also use skill `ui-smells` (R1 to R8); every GUI built or changed runs skill `unslop`.
- Parity: an app and its MCP server offer the same features under the same rules (validation, confirmation, refusals) from shared code; add a feature to both in one change or list the gap with Peter's reason in the project `AGENTS.md`.
- Code mode: own MCP servers with > 8 tools or > 12 kB of definitions are code-mode MCPs (search, describe, sandboxed execute; writes only via confirm_write); kit `~/code/mcp-codemode-kit`.
- Delegation: in OpenBot, coding subtasks go via `send_message` to provider specialists (`ChatGPT Sol`, `Gemini Specialist`, `Copilot Engineer`, `Qwen Engineer`; plans and reviews `ChatGPT Astra`) with skill `native-coding-delegation`; the coordinator reviews diffs and merges.
- Atlas: in code sessions suggest `/atlas` when a project lacks `.atlas/model.json`, after larger changes, or when Peter asks how parts connect; `atlas-refresh` rebuilds maps without tokens; never for projects in `~/sync/ai/atlas/exclude.txt`.
- Loop: DISCOVER > DECIDE (security, scope) > ACT (minimal change) > VERIFY. Complete, runnable code, no placeholders or `# TODO` unless asked; validate inputs, sanitize boundaries, handle errors explicitly; follow openSUSE/Zsh/Docker conventions. Debug: after two failed attempts stop, re-check assumptions, present alternatives with trade-offs.
- Git: commit and push verified changes without asking (Conventional Commits). On `main`/`master`: feature branch, push, `git pull --ff-only` on the default branch, `git merge --no-ff`, push. Work on an existing long-lived branch (e.g. `laptops`) stays there; merging it needs approval. Never commit secrets or force-push; never pipe `git push` into `tail` or `grep`; delete a source branch only after its commits are verified on the remote; stop and report failing hooks, tests, push or merge (`git merge --abort` on conflicts).
- Publish: projects with a release or deploy path publish after every verified, pushed change without asking (command in the project `AGENTS.md`); gates in the map or a project still apply (client repos, grade releases, hidden trip documents, read-only hosts, billable actions).

## Knowledge map
<!-- Claude Code imports the existing path, Antigravity the absolute include, OpenCode via `instructions`. -->
@~/sync/ai/WORKSTATION.md
@~/storage/shared/sync/ai/WORKSTATION.md
@[knowledge map](/home/Adrixan/sync/ai/WORKSTATION.md)
