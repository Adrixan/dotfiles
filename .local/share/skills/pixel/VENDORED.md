# Wet Pixels (`pixel` skill), vendored

Upstream: https://github.com/DeadInternetStudios/wet-pixels (MIT). Pinned on purpose: third-party code and prompts that run inside agent sessions, so an upstream change must not arrive unreviewed. Update only after a new review of the diff.

- Reviewed: release v0.2.0-alpha.1 (pre-release, 2026-12-30; upstream has no stable release yet), asset `pixel.zip`, sha256 `9d73830f0ab11c527ab28bd91e6f580663bf8eb38d52564fd68603b9c26ce665`, identical to `skills/pixel` at the tag. Files unmodified; only `LICENSE` and this note were added.
- Review (2027-01-01): Python plus Pillow only, no network access, no telemetry, no hidden text in the prompts. Subprocesses: only the Godot executable (isolated HOME). Deletes only its own temporary files. Pillow 13.0.0 advisory GHSA-rr9w-vmjp-9cg9 (ImageMath) does not apply: ImageMath is not used.
- Works without Godot: import, proof, sheet and JSON export, unlit layouts. Live view, lit captures and HTML export need Godot 4.8 stable. Opening a foreign Godot project runs its code: trusted projects only.
