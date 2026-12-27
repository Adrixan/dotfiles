---
name: writing-for-agents
description: "Rules for writing and pruning text that agents load: AGENTS.md, CLAUDE.md, knowledge maps, skills, agent profiles, handoffs. Use before creating, extending or trimming one of these files."
---

# Writing for agents

Goal: the agent takes the same process every run, for the fewest loaded characters. Size caps and ownership rules of the project or setup win over everything here.

## Where a rule belongs

Always-loaded text is paid for in every turn of every session. Put each piece on the lowest rung that still works:
1. **Automatic check** (linter rule, test, hook, CI job): anything mechanical. A check replaces the rule text.
2. **Always-loaded file** (`AGENTS.md`): what nearly every task needs and an agent cannot find by looking: unwritten conventions, reasons, gotchas, hard limits.
3. **Skill or linked document**: what only some tasks need, reached through one pointer line.
4. **Nowhere**: what one file or one command already shows (`package.json` scripts, `--help`, directory layout). A copy of it goes stale.

Each meaning lives in one place; other files point there.

## Pointers and skill descriptions

The wording of the pointer decides whether the material gets read. State what it is and the distinct cases that need it, the most telling word first. One trigger per case: synonyms for the same case are waste. If a must-read document is missed, sharpen the pointer before moving the text inline.

A skill the agent never has to find by itself gets `disable-model-invocation: true`: no listing cost, but someone must remember its name. Check past use before adding or keeping one.

## Steps and rules

- End each step with a condition the agent can check, and make it exhaustive where it matters: "every changed model covered by a test" beats "add tests".
- State the wanted behaviour. A ban stays only for a hard limit, together with what to do instead.
- Use one established term per concept and repeat exactly that term.
- Give the reason where a rule looks odd; an agent can then handle the case the rule did not foresee.
- Keep a concept's definition, rule and exceptions together under one heading. Text only one branch needs goes behind a pointer.

## Pruning pass

Run it on every edit, over the section you touch:
- **No-op**: would the agent do this anyway? Delete the whole sentence. When unsure, compare a run with and without it.
- **Stale**: does the path, command, version or person still apply? Verify, then fix or delete.
- **Duplicate**: keep the authoritative place, replace the rest with a pointer or nothing.
- **History**: dates and incidents stay only where they explain a rule still in force; the rest belongs in git or a details file.
- **Conflict**: two rules that cannot both hold need a stated winner. Ask the owner when the winner is unclear.

A rule the user gave as a standing order is theirs: tighten its wording, and ask before removing or weakening it.

Afterwards compare the size before and after against the cap, and read the result once as an agent with no other context.
