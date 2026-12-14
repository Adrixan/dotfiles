---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. Explicit use only ("grill me", a plan or design to stress-test); for a method Peter merely prescribes, the global "Ask why" rule (one AskUserQuestion with guessed reasons) stays the default.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, then wait for the user's answers before the next round.

Ask with **selection buttons** (workstation change, Peter 2026-12-14): put each round into the harness's question tool (Claude Code: `AskUserQuestion`), never as plain text when that tool exists.

- One question per frontier decision: `question` states the decision in a full sentence that stands on its own (the dialog may be all the user sees), `header` is a short label (at most 12 characters, e.g. "Q1 Storage").
- 2 to 4 `options` per question, each a distinct choice with a one-line `description` of its consequence or trade-off. Your recommended answer is the first option, its label ending in "(Recommended)". The user can always type another answer ("Other"), so leave that option out.
- Use `multiSelect: true` only where several choices can hold at once.
- At most 4 questions per call: a larger frontier takes several calls in the same round, the most fundamental decisions first.
- Context the options need (a finding, a constraint) goes into the question text, briefly; longer background goes into one short message before the call.
- Only without such a tool fall back to text: number each question (**Q1**, **Q2** ...), list the choices, give your recommended answer, and word it so "yes" accepts the recommendation.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, every fact looked up, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
