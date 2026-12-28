---
name: explainer-video
description: "3Blue1Brown-style explainer video with Manim CE, animations timed to the narration, plus class slides (manim-slides). Tuned for Informatik, Digitale Grundbildung, networking, IT security, science and the Prof. Aufner channel. Use for an explainer video, Erklärvideo, Lernvideo, Manim animation, explaining Short or Reel, or animated class slides."
---

# Explainer video (Manim CE)

Produces a 1080p30 mp4 (16:9 or 9:16) from Python scenes: Manim draws on a transparent canvas, a compositor puts it on the chosen background, narration is aligned word by word with faster-whisper, and `make.py final` muxes, normalises to -16 LUFS and concatenates. The same engine builds a one-file HTML slide deck for the beamer. Adapted from reysu/ai-life-skills `prompts/explainer-skill-builder.md` (Higgsfield sandbox) for a local Manim CE install.

## Requirements

- A host with the Ansible role `manim` (`~/code/ansible-opensuse-server`, `enable_manim=true`): Manim CE, manim-slides, manim-dsa, faster-whisper and OpenCV in the uv tool env `~/.local/share/uv/tools/manim` (Python 3.13), TeX Live for `MathTex`, fonts Inter, Space Grotesk, JetBrains Mono NL, Source Sans 3. Nightly upgrades come from topgrade.
- No such env: stop and say so; install it through the role, never with ad-hoc `pip`.
- Small hosts (2 cores): `make.py` renders one scene at a time (`EV_JOBS` raises it). Run full builds detached (`setsid nohup .venv/bin/python make.py render > out/render.log 2>&1 &`) and poll.

## Start a project

```zsh
~/.local/share/skills/explainer-video/scripts/new-project.sh ~/Videos/explainers/<slug>
cd ~/Videos/explainers/<slug>
```

The script copies `template/`, links `.venv` to the tool env and refuses a non-empty folder. Every command below runs from the project root with `.venv/bin/python`. Two example scenes (binary search) and an example deck (HTTPS and an eavesdropper) show the helpers; replace them.

Settings live at the top of `script.py` (env `EV_STYLE` and `EV_FORMAT` override for a test render):

| Setting | Values | Use |
|---|---|---|
| `STYLE` | `brand` (default) | Bioluminescent Night: dark #121212, Inter, Space Grotesk, Fern and Mint accents; channel videos and Code-Alongside |
| | `school` | School CD: white, Source Sans 3, indigo #003863, sage green; class material, beamer in bright rooms |
| | `plain` | White, DejaVu Sans, neutral palette |
| `FORMAT` | `16:9`, `9:16` | YouTube and beamer; Shorts and Reels |
| `LANG` | `de` (default), `en` | Aligner language |
| `NARRATION` | `elevenlabs`, `own`, `none` | Sets `synthetic_voice` in the sidecar JSON |
| `VOICE` | name | Voice name for the delivery note |
| `MAX_MB` | number or `None` | Two-pass size cap (95 for messengers) |
| `SLIDES` | class name | Deck class in `deck/deck.py` |

Amber is the warning and security colour in every style (`AMBER`, `warn_badge`, `trust_boundary`); never use it for decoration.

## Narration

Pick one per video and record it in `script.py`:
- **ElevenLabs** (`NARRATION = "elevenlabs"`): in OpenBot, `Projects & Media` loads the `elevenlabs` MCP server directly (no `rc` media roles). Outside `Projects & Media`, hand the scene texts to `Projects & Media` via `openbot.send_message` (`expectsReply: true`) with the exact text per scene, the voice, and the target folder, and wait for the file paths. Inside `Projects & Media`: one request per scene with the exact scene text, same voice for every scene, estimate the credits first, above 5,000 credits show the estimate and wait for Peter's go, log the usage in `~/Obsidian/Adrixan/AI/ElevenLabs-Credits.md`. Voices: Peter's own cloned voice, ElevenLabs stock or library voices, or designed voices; never a voice that imitates a real third person.
- **Own recording** (`"own"`): Peter records one file per scene (any format ffmpeg reads), reading the scene text as written.
- **Silent** (`"none"`): scenes run for `silent_len`; the cues fall back to `silent_at`. Fine for drafts, slides and loops with music.

Then per scene: `.venv/bin/python align.py s01_name path/to/s01.mp3`. Below about 90 % matched words the tool warns: listen for a misread or a changed word, fix the audio or the text, align again. `WHISPER_MODEL=medium` helps with hard audio (slower). `.venv/bin/python cues.py s01 s02` prints the sentence start times.

## Workflow

1. **Research** from primary sources (RFCs, standards, the Lehrplan, original papers, official docs) and settle every number before writing; flag anything contested. Security topics: explain the mechanism and the defence, never a working attack recipe.
2. **Script** in `script.py`: `SCENES = [("s01_name", """narration"""), ...]`. 155 to 170 spoken words per minute (30 s about 80 words, 3 min about 500), 15 to 70 s per scene, at least 3 s of speech each. Spell numbers, symbols and code as they are spoken ("zweiunddreißig", "O von n", "i plus eins") so alignment matches; one idea per scene.
3. **Narration** and alignment (above), or `silent_len` per scene for a silent draft.
4. **Scenes:** one file per narration block, `scenes/sNN.py` with class `SNN(WScene)` and `name = "sNN_name"` matching the `SCENES` key. Keep the `sys.path` preamble of the examples.
5. **Render and review:** `make.py render s01 s02` (transparent mov per scene), `make.py post s01 s02` (composite onto the background), `sheet.py s01 1 4 8 12` (contact sheet `out/sheet_s01_0.jpg`). Read the sheet image, fix layout, overlaps and `[late Ns]` warnings, render again.
6. **Assemble:** `make.py final` writes `OUTPUT` plus the sidecar `<OUTPUT>.json` (format, language, narration, `synthetic_voice`, voice, scenes). Pull frames at the scene boundaries and check them. Then `python3 ~/.local/share/skills/explainer-video/scripts/check-video.py VIDEO --sheet out/check.jpg` (works on any mp4): finds black pictures, stills over 3 s, silent starts, pauses over 1.5 s, wrong loudness or size. Fix every FAIL in the scene or the narration and run it again; name each WARN you keep in the delivery.
7. **Slides** (optional): `make.py slides` builds `out/deck.html`, one self-contained file; arrow keys or clicks step through the `next_slide()` stops. `.venv/bin/manim-slides present Deck` presents live from the project root.

## Scene API (`engine/base.py`)

- Timing: `self.cue("phrase", silent_at=2.0, off=-0.2)` waits for the phrase once audio is aligned, else until `silent_at` seconds (drafts render before the audio exists). `self.go("phrase")`, `self.t("phrase")` (its time), `self.left("phrase")` (seconds until it, a handy `run_time`) need aligned audio; `self.at(seconds)` works always; `nth=` picks a later occurrence. Every scene ends with `self.finish()`.
- Text: `label(s, size, color, slant=, weight=)`, `heading(s, size)`, `mono(s, size)`, `tex(r"\log_2 n", size, t2c={"n": GREEN})` (real LaTeX).
- Shapes: `wash(mob, color, opacity)`, `ink(mob, color, width)`, `path_through(points)`, `region(points, color)`, `bloom(mob)`, `curved_arrow(a, b, bend=)`.
- Layout: `fit(mob)` shrinks to the safe width; `PORTRAIT`, `SAFE_W`, `SAFE_TOP`, `SAFE_BOTTOM` let one scene serve both formats (`VGroup(a, b).arrange(DOWN if PORTRAIT else RIGHT)`). Safe area: 16:9 |x| < 6.8, |y| < 3.6; 9:16 |x| < 3.4, -4.6 < y < 6.2 (the platform UI covers the bottom). One unit is 135 px in both formats.
- Colours from `engine/style.py`: `BG PANEL INK MUTED GREEN MINT AMBER BLUE PURPLE PINK RED ORANGE YELLOW GREY`, fonts `FONT HEAD MONO`, code theme `CODE_STYLE`.

## CS helpers (`engine/cs.py`)

Import with `from engine.cs import *` (includes everything from `base`).
- Data structures (manim-dsa, styled to the theme): `array(values, color, indexes=True)`, `stack(values)`, `graph(adjacency, positions=None, layout="kamada_kawai_layout")` (weighted: `{"A": [("B", 4)]}`), `tree(adjacency, root=)`. Changes animate through `.animate`: `self.play(arr.animate.swap(0, 3))`, `st.animate.append(4)`, `st.animate.pop()`. `mark(g, nodes=[...], edges=[("A", "C")])` returns highlight animations for a path. Give explicit `positions` when the layout matters; scaling a graph shrinks its labels.
- Code: `code_block(src, "python", line_numbers=True, size=0.8)` on a panel in JetBrains Mono NL (the ligature-free cut; plain JetBrains Mono breaks Manim `Text`).
- Networks: `device(name, kind, sub=)` with kind client, user, server, service, router, db, cloud, attacker; `link(a, b, dashed=)` (edge to edge); `packet(text, color)`; `send(pkt, a, b, run_time, path_arc)` returns the move animation, fade the packet out on arrival.
- Security: `padlock(color, closed=)`, `key_icon(color)`, `warn_badge(text)`, `trust_boundary(mobs, "Vertrauensgrenze")`, `bits("01000001")`.

## Pacing and craft

- Open on the hook: something on screen at frame 0, no title card, no lead-in silence.
- Hook sentence: one idea, its concrete word or number among the first three words, clear to someone who sees nothing else of the video. Draft three of different types (question, number, common mistake, myth with source, before and after), keep the one the video fully answers.
- Something moves on every sentence; a still frame beyond about 3 s reads as a stall.
- Cue on distinctive phrases of three or more words; cues match the first occurrence (use `nth=`).
- Fix `[late Ns]` with shorter run_times or a negative `off`. A changed narration changes the timing: render every scene again.
- Fade finished labels out before the next motion uses their space.
- Text on filled shapes: high contrast and size 0.38 or larger; on 9:16 nothing important below y = -4.6.
- Real data: compute the actual numbers (array contents, hash values, step counts) and animate those; label anything schematic as schematic.
- Manim diagrams for spatial and causal ideas; images (`ImageMobject`) only where the picture itself is the point.
- End on the last idea, no sign-off line.

## Prof. Aufner and teaching

Applies when the video is for the channel or a class (the project's `AGENTS.md` in `~/Obsidian/Adrixan/AI/Claude.ai/Projects/Prof. Aufner/` is authoritative):
- German, "du", for students aged 10 to 18 and their parents; treat them as capable, never childish. Brand style for the channel, school style for class material unless Peter says otherwise.
- Minor protection: no real students, names, faces, voices, class lists, grades or anything that identifies a class or the school, in visuals, narration and media requests. Example data is invented and looks invented (Laptop 192.168.1.20, "Alex", "Team Blau").
- Safety topics (cyberbullying, sextortion, scams, data leaks) end with the Austrian help resources: Rat auf Draht 147, Saferinternet.at, Internet Ombudsstelle.
- AI voice: with `synthetic_voice: true` in the sidecar, the upload sets the platform's synthetic-media label (YouTube `containsSyntheticMedia`). Manim animation alone needs no label.
- Delivery for the educator role: render where the env lives, then copy the mp4, its sidecar JSON and, for slides, `out/deck.html` into `media-inbox/<YYYY-MM-DD> <topic>/` of the Prof. Aufner folder and send the paths back to the requesting session. Publishing stays with the educator role and its rules.

## Limits

- Review is by stills and contact sheets only. Say so in every delivery: motion feel, timing and pronunciation need a human watch-through.
- Not ported from the original: Higgsfield models, watercolor compositor, generated plates, MathJax (real LaTeX is installed).
- The compositor draws a flat background; textures and plates go into the scene as `ImageMobject`.
