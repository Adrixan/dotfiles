---
name: copilot-handoff
description: Hand well-specified, test-covered development work to GitHub Copilot Fusion with the `cpx` command to save cost, then review the result. Covers when a task fits (mechanical or medium tasks, boilerplate, migrations, test writing, refactors under tests) and when it does not (security-sensitive code, client or minors' data, architecture decisions, untested code), how to write the task, the review step, the data rule (own repositories only) and the AI-credit cost on the Copilot Pro plan. Use when Peter asks to delegate, offload or hand coding work to Copilot, Copilot Fusion or `cpx`, asks for a cheaper way to get a coding task done, or when a Claude session in a code project meets a task or batch of routine coding tasks that Copilot could do at lower cost (then ask Peter first).
---

# copilot-handoff
`cpx` runs GitHub Copilot Fusion headless as a regular harness with full tool, file and web access in a fresh git worktree (branch `cpx/<slug>`), then runs the project's tests and prints a summary with the diff. It never merges or pushes. Full reference: `cpx --help` and the README next to the script; health check: `cpx doctor`. Multi-backend delegation (Copilot or Qwen, routing, sandbox, one ledger): skill `delegate`, which calls cpx for Copilot.

## Offering it (Peter, 2026-12-12)
In code projects, when a task fits (section Fit) and cpx would save real cost, ask Peter once with AskUserQuestion whether to hand it to cpx, before starting it yourself; options: hand it to cpx, keep it in this session. Not for every small edit, and not again for the same task after his answer. Unattended sessions do the work themselves and name the cpx candidate in the handoff.

## Fit
Hand over:
- Well-specified tasks with a clear end state: boilerplate, CRUD endpoints, data mappers, CLI flags, config plumbing.
- Mechanical changes: renames across files, API migrations, deprecation fixes, lint cleanups, dependency upgrades with their API changes.
- Test writing for existing, understood behaviour; raising coverage of a module.
- Refactors that existing tests pin down.
- Medium features in a single module, when acceptance criteria and tests define "done".

Keep in a Claude session (or with Peter):
- Security-sensitive code: authentication, authorization, crypto, input validation at trust boundaries, sandboxing, secrets handling, infrastructure and firewall configuration.
- Repositories with client data, minors' or students' data, or personal data, and client repositories in general (cpx refuses most of them; do not work around a refusal).
- Architecture and design decisions, cross-cutting changes, anything that needs judgment about trade-offs.
- Code without tests (cpx refuses when no test command exists), debugging of unclear failures, flaky tests.

## Writing the task
One task per run, written so that a capable stranger could finish it without asking:
- Goal in one sentence, then the expected behaviour, including edge cases and error handling.
- Files or modules in scope, and what must not change (public API, file formats).
- Acceptance criteria that tests can check: "X returns Y for Z", "throws TypeError when ...", "npm test passes".
- The test and lint commands, if the repository has unusual ones (else cpx reads them from `.agents/cpx.conf`, AGENTS.md or the manifests).
- Conventions worth repeating (style, naming, language of comments).
- Never secrets, tokens, real personal data or customer data in the task text.
Long or multi-part work: split it into several runs that each end in a green test suite. cpx warns about tasks that look too big or lack acceptance criteria.

Example: `cpx ~/code/<repo> "Add an exported function clamp(value, min, max) in src/clamp.ts that limits value to [min, max] and throws RangeError when min > max. Acceptance: tests in src/clamp.test.ts cover below, inside, above and the error case; npm test and npm run lint pass."`
Dry run first when unsure: `cpx -n ...` shows the checks, the worktree and the exact Copilot command.

## Review (never trust the output blindly)
1. Read the summary: exit, checks, AI credits, and whether the Fusion tier fell back.
2. Read the full diff (`git diff <base>..cpx/<slug>` as printed), not only the stat. Fusion does not undo file edits of discarded drafts, so look for stray changes outside the task.
3. Rerun the tests yourself in the worktree; check that new tests assert real behaviour and were not weakened or skipped.
4. Second look for security: input handling, injection, path handling, error messages that leak data, unexpected network or file access, new dependencies (latest release past the cooldown, audit clean), disabled checks. Copilot had direct access to the machine: also check that it changed nothing outside the worktree that matters.
5. Then merge by the usual git rules (feature branch, Conventional Commits, push) or discard with `cpx rm <slug> --force`. Fix small issues yourself, or run cpx again with a corrected task.

## Data rule
The code of the repository and the task text go to GitHub's servers. Only Peter's own repositories, and only those without client data, minors' data or other personal data. cpx enforces a deny list, the client-repository marker, AGENTS.md markers (`private-sensitive`, `cpx: deny`, minors' or student data), the repository owner and a secret scan; mark a repository `private-sensitive` in its AGENTS.md to exclude it.

## Cost and plan
- Billing in AI credits (1 credit = 0.01 USD) per model Fusion uses, at that model's standard rate; paid plans get 30 % off Fusion model costs until 2026-12-31.
- Copilot Pro: 1,500 AI credits a month (1,000 base plus 500 flex), Fusion Standard only; High needs Pro+, Max needs Max, Business or Enterprise. cpx defaults to Standard and falls back to it when a higher tier is not in the plan.
- cpx caps each run (`--budget`, default 100 credits = 1 USD, minimum 30; a soft cap) and records time and credits in `~/.local/state/cpx/ledger.jsonl` (`cpx ledger`). Small tasks cost well under one credit.
- Prefer cpx over a Claude session for the routine tasks above; the review step still needs a Claude session or Peter, so batch reviews.
