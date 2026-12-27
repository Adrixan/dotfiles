---
name: diagnosing-bugs
description: "Diagnosis loop for hard bugs, flaky failures and performance regressions: a fast red/green reproduction first, then hypotheses, one-variable probes, fix with regression test. Use when something is broken, throwing, flaky or slow and the cause is not obvious, or when an earlier fix did not hold."
---

# Diagnosing bugs

For bugs whose cause is not visible at first look. An obvious one-line cause goes straight to phase 5: the regression test still applies. Skip any other phase only with a stated reason.

Redact secrets in every command, log and captured artifact you show: write `<REDACTED>`, keep credentials in environment variables, quote only the lines that carry the signal.

## 1. Build a tight loop that goes red

This phase decides the outcome: with a fast pass/fail signal for this bug, the cause falls out of bisection and probing; without one, reading code only produces theories. Try in roughly this order:
- failing test at the seam that reaches the bug (unit, integration, end to end)
- HTTP script against a running dev server, or a CLI call with a fixture diffed against a known-good output
- headless browser script asserting on DOM, console or network
- replay of a captured request, payload or event log through the code path in isolation
- throwaway harness around one service or function (in `.scratch/`)
- property or fuzz loop for "sometimes wrong"; `git bisect run` when a good state is known; old against new version on the same input
- last resort, when only a person can trigger it: give the user one step at a time with the exact observation you need back

Then tighten it: faster (narrow scope, cached setup), sharper (assert the reported symptom instead of "did not crash"), deterministic (pinned time, seeded randomness, isolated files, no network). For flaky bugs raise the failure rate (repeat, stress, narrower timing windows) until it is high enough to debug against; keep the load within what the machine can carry.

Done when you can name **one command** that you have already run, that fails on the user's exact symptom, gives the same verdict every run and takes seconds. If you catch yourself building a theory from code before this command exists, go back to building it.

No loop possible: say so, list what you tried, and ask for the missing piece (access to the environment that shows it, a redacted log or recording, or permission for temporary instrumentation). Label any fix you offer without a loop as unverified.

## 2. Reproduce and minimise

Confirm the loop shows the failure the user described and no neighbouring one. Record the exact message, output or timing. Then remove inputs, callers, config and steps one at a time, rerunning after each cut, until every remaining element is needed for the failure.

## 3. Hypothesise

Write 3 to 5 ranked hypotheses before testing any; a single one anchors you. Each states its prediction: "if X is the cause, changing Y makes the failure disappear". Drop those without a prediction. Look up platform or library behaviour in its source or docs instead of assuming it. Ask the user only when their knowledge would reorder the list and you cannot look it up.

## 4. Probe

Each probe tests one prediction and changes one variable. Prefer a debugger or REPL, then targeted logs where the hypotheses differ. Tag every temporary log with one unique prefix such as `[DEBUG-a4f2]`. For performance take a baseline measurement first (timing harness, profiler, query plan), then bisect.

## 5. Fix with a regression test

1. Turn the minimised case into a test at a seam that exercises the real pattern as the caller triggers it, and watch it fail for the right reason.
2. Apply the smallest fix, watch the test pass.
3. Rerun the original, unminimised loop.
4. Search for the same pattern elsewhere in the repo and report or fix it.

No seam that can hold the test: that is a finding. Say it in the commit message and the report; a shallow test that cannot fail on this bug gives false confidence.

A fix that did not hold means the cause was wrong: undo it and return to phase 1 or 3. After the second failed fix stop, re-check the assumptions and present alternatives with their trade-offs.

## 6. Clean up

Before reporting done: the original loop is green, the regression test is in the commit (or its absence explained), `grep` finds no debug prefix, throwaway harnesses are gone, and the commit message names the confirmed cause.
