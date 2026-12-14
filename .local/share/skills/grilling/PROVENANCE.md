# Provenance
- Source: https://github.com/mattpocock/skills, `skills/productivity/grilling`, commit 7dd7987c1ed67ba8703b93955830fc755546ec21 (2026-12-13 08:56 UTC; past the 24 h cooldown at review time 2026-12-14 18:35 UTC). Licence: MIT (LICENSE, Matt Pocock).
- Installed 2026-12-14 by Peter's order via the Greeter (he pasted `npx skills@latest add mattpocock/skills --skill=grill-me --skill=grilling`); vendored by hand instead of the npx CLI (supply chain, writes into harness folders).
- Review: prompt text only (SKILL.md, `agents/openai.yaml` for Codex); no scripts, hooks, network calls, allowed-tools or permission changes.
- Fit with the global "Ask why" rule: "Ask why" is the cheap always-on default (one AskUserQuestion with guessed reasons when Peter prescribes a method). `/grill-me` and "grill me" requests start `grilling`: rounds of numbered questions over a plan's design tree, each with a recommended answer, until Peter confirms a shared understanding. Use it only when asked.
- Local changes: the `description` gained the last sentence on explicit use and "Ask why"; the round format asks with selection buttons (AskUserQuestion, recommended option first) instead of a text block, with the text format kept as fallback (Peter, 2026-12-14: "Ändere grilling ab, sodass es auswahlknöpfe bietet").
- Update: only after reviewing the upstream diff; then update the commit above.
