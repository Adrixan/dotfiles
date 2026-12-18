---
name: ui-smells
description: Rules R1 to R8 against LLM-typical interface slop (eyebrow labels, context leaks in copy, fake telemetry badges, aurora gradients, nested and notched cards, emoji decoration, marketing verbs, counter-trend editorial styling), a pre-commit checklist, and how the rules limit the Bioluminescent Night branding. Use for any UI work: web pages, landing pages, dashboards, components, CSS, interface copy and microcopy, Android or web game UI, school portals; and for every UI review or audit of an existing interface. Load it next to modern-web-guidance before writing or changing UI.
---

# ui-smells
Derived from "LLM UI Smells & How to Avoid Them" (birep, GitHub gist, read 2026-12-08). The rules limit how the branding is used; they do not replace it.

## Ground rule
Every visual element is motivated: it orients, shows a state or lowers friction. Ask before adding one: "Which state or task does this communicate?" No answer: remove it. A choice that exists only to show it can be built: delete it.

## Rules
- R1 No eyebrows. No uppercase, tracked or monospace labels above headings ("// SYSTEM STATUS", "01 / FEATURES"). If the heading already carries the meaning, the label goes. Monospace only for real code, paths, commands and tabular numbers.
- R2 No context leak in copy. Visible text describes only what users need. Never: build tools, backend, prompt parameters, implementation details ("Built with Hugo", "runs locally in your browser", "real services, no mocks", "AI-generated"). Privacy statements only where a decision depends on them (consent, upload).
- R3 No fake telemetry. No permanent badges on static content (ACTIVE, VERIFIED, LIVE, SYNCED, READY, pulsing dots). Badges only for exceptional states (OFFLINE, ERROR, SYNCING with a count). Animation only for running background work and it ends with it; respect `prefers-reduced-motion`.
- R4 No aurora default. No indigo or violet primary without a brand reason, no 135-degree gradients as decoration, no blurred colour blobs, no glow orbs. Palette: neutral surfaces plus one accent. Surfaces flat; a gradient only where it encodes data (heatmap, scale).
- R5 No fingernail cards, no card nesting. No notch or pill tabs on card edges, no card inside a card, no grid of identical rounded cards as the default layout. Separate content with spacing, rules and typographic hierarchy; a card only for a real unit that is clicked, dragged or selected on its own.
- R6 No emoji or icon decoration. No emojis in headings, navigation, buttons or lists. One icon set; icons only where they speed up recognition (actions, status), always with a text label or accessible name. Exception: children's learning games, where picture symbols are the content.
- R7 Literal, calm copy. Banned: elevate, supercharge, unleash, streamline, empower, and German equivalents ("revolutioniere", "entfessle", "auf das nächste Level"). No hint that repeats the button text. A disabled button does not carry the hint as its label; the reason stands next to it or as a field error. Taglines name what people do: "Assign bugs, track progress, ship updates." School audiences: age-appropriate wording, never preachy.
- R8 No counter-reflex style. Cream surfaces, editorial serifs with monospace, terracotta or sage and double slashes are a smell too. The design language follows medium and domain (learning game, consulting, dashboard), not a trend.

## Branding reconciliation (Bioluminescent Night)
- Glassmorphism only for layers above content (modal, menu, sticky header), never the default for every card or panel.
- Colour roles stay and are motivated: Digital Fern #4ADE80 is the one accent (active states, CTAs, links); Cyber-Mint only for learning highlights; Signal Amber only for warnings and security advisories.
- Space Grotesk or Chakra Petch for headings, Inter or Public Sans for UI, JetBrains Mono only for code (R1).
- Dark by default stays; WCAG AA contrast wins over looks.
- Children's learning games keep their picture symbols (R6 exception).

## unslop companion (Peter, 2026-12-18)
Every GUI that is built or changed also runs skill `unslop` (its nine passes and checklist) after this skill. Where the two differ:
- This skill and the branding win. Bioluminescent Night and other existing brands count as the real brand: unslop runs in polish mode, keeps palette and type, and takes its direction from the brand. Products with their own identity (children's learning games, standalone apps) derive a direction as unslop describes.
- Space Grotesk, Chakra Petch, Inter, Public Sans and JetBrains Mono are chosen fonts, never swapped as "defaults nobody chose".
- Children's learning games keep picture symbols (R6 exception) despite unslop's "no emoji".
- unslop's stop after the direction applies only when Peter asks for an unslop redesign. New GUIs and autonomous runs write the audit and direction into the report or handoff and continue.
- No image generation unless Peter asks: write the prompt and leave a slot of the right size. Story video only on request; keep the CC BY credit.
- Hero scene rules are for landing pages; dashboards, school portals and games follow their medium (R8).

## Checklist (before every UI commit)
- Motivation: every element has a function (ground rule).
- Eyebrows: no labels above headings (R1).
- Leak: no text about technology or the prompt (R2).
- Telemetry: no permanent badge, no permanent animation (R3).
- Colour: one accent, flat surfaces, no aurora (R4).
- Containers: no card grid as default, no nesting, no notch tabs (R5).
- Iconography: no emojis, one icon set, labels on icons (R6).
- Copy: literal, no marketing verbs, no duplicate hints (R7).
- Style: neither stock SaaS nor indie pose (R8).
- unslop: its checklist passes too.

## Reviews
For a review of an existing UI, report each finding as rule, location (file and selector or screen), what is there, and the minimal fix; order by user impact. Fix only what the review was asked to fix.
