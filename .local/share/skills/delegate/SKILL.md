---
name: delegate
description: Coordinate other coding agents with the `delegate` CLI (project ~/code/agent-orchestrator) to cut Claude cost: write a task spec, let the router pick Gemini on Peter's Google AI Pro plan (Antigravity CLI `agy`), Copilot Fusion (through cpx) or Qwen on Alibaba Cloud Model Studio (each engine in a bubblewrap sandbox), run it in an isolated git worktree, then review the branch, diff, checks and cost. Media jobs inside OpenBot go to the Projects & Media teammate. Use when Peter asks to delegate, offload, hand off or orchestrate coding work to other agents, Qwen, Copilot, Gemini or Grok, asks for a cheaper way to get routine coding done, wants a project switched to or from coordinator mode (`delegate project on|off`), or whenever a coding task in one of Peter's own repos comes up (default since 2026-12-16: delegate without asking, Claude only coordinates and reviews).
---

# delegate
`delegate` runs one task spec on a cheaper agent and returns a review branch; it never merges or pushes. Project rules and design: `~/code/agent-orchestrator/AGENTS.md`, `docs/design.md`. Copilot specifics (fit, review checklist, credits): skill `copilot-handoff`.

## When
Same fit as `copilot-handoff`: boilerplate, mechanical changes, test writing, refactors under tests, medium single-module features with tests. Not: security-sensitive code, architecture decisions, untested code, unclear debugging.
Default (Peter, 2026-12-16): every agent and session (OpenBot agents, rc roles, unattended runs) is a coordinator for coding in own repos: hand fitting tasks to `delegate` without asking, split larger work into several specs, keep Claude for specs, review and merges. Claude writes the code itself only when the router refuses (exit 3), no backend is left (exit 4: caps or keys), a backend run fails on quota or credits (no automatic fallback: retry once with `--agent copilot` or `--agent qwen`), or the task does not fit. Tasks of a few lines cost more to specify than to write: do those directly. A project switched to mode `ask` keeps the ask-first rule.

## Project switch (Peter, 2026-12-14)
A ~/code project can be switched to coordinator mode: `delegate project on <folder> [--mode ask|auto]`, `delegate project off <folder>`, `delegate project status|list`. The list `~/sync/ai/delegate-projects.txt` feeds rc's code-session hook, which adds a "Delegation: ON" line to the session context of that project's `rc code` sessions (new sessions; `rc restart code-<folder>` for a running one). Mode `ask`: offer delegation once per fitting task. Mode `auto`: the session is the coordinator and hands fitting tasks to `delegate` without asking; it still reviews every branch before merging. Switching on runs the data guard; refused projects stay off. When the session context says Delegation ON, follow that mode instead of the ask-first rule in When.

## Data rule
No personal-data ban (Peter, 2026-12-16: "remove the personal data ban on all repos and instances"; asked back he chose "Everything, I accept the risk"): `data_guard=off` in `~/.config/cpx/config`, so client repositories, minors', students' and personal data may go to every backend. Secrets never: the secret check still refuses with exit 3; never work around it. Gemini runs on a consumer Google AI Pro plan whose interactions Google may use to improve its products, and Qwen on Alibaba Cloud (Singapore, Chinese parent group); Peter accepted that risk. `data_guard=on` restores the old rule (own repositories without client, minors' or personal data).

## Steps
1. `delegate new /path/task.md`, fill in: `repo`, `agent` (auto, gemini, copilot, qwen), `kind`, `files`, `forbidden`, `tests`, budget, a `# Goal` and bulleted `## Acceptance criteria`. One task per spec, each ending in a green suite; no secrets in the text.
2. `delegate route task.md` (data guard, checks, chosen backend), optional `delegate run -n task.md`.
3. `delegate run task.md` (or `--agent copilot|qwen`); `--json` for machine-readable output.
4. Review like `copilot-handoff` step 3 to 5: full diff (`git -C <worktree> diff <base>..HEAD`), rerun the checks, look for weakened tests, stray files, new dependencies, network or file access; FORBIDDEN or out-of-scope lines in the summary need a look first. Merge by the git rules or drop with `delegate rm <slug> --force` (cpx runs: `cpx rm <slug> --force`).
5. `delegate ledger` shows runs and this month's cost per backend.

## Backends
- gemini (Peter, 2026-12-16: "hand more work over to Gemini models and use claude only as an orchestrator"): the unmodified `agy` CLI headless with `gemini-4-neon-high` on the Google AI Pro quota, in bubblewrap, telemetry off, its OAuth token only byte-copied into the sandbox home (never print or reuse it); default first route.
- copilot: cpx, Copilot Pro AI credits; second route.
- qwen: Qwen Code, `qwen4-max`; Token Plan key `BAILIAN_TOKEN_PLAN_API_KEY` (preferred when present, Peter's order; its terms forbid scripted use, so runs warn and the key may be suspended) or pay-as-you-go `DASHSCOPE_API_KEY`, both in `~/.config/ai/env.local` (Peter's; never print them). Coding Plan keys are refused.
- grok: stub, not wired yet.
- media: in OpenBot send the brief to the Projects & Media teammate. From an rc session `delegate media music|voice|visual brief.md` starts the role with the brief; a running role needs the brief by SendMessage (ListAgents); results: `delegate media <role> --results <time>`. Cost rules stay in the media roles.
