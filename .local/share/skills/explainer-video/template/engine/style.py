"""Looks for explainer videos. script.py picks one with STYLE = "brand" | "school" | "plain".

Every style defines the same names, so scenes stay portable between looks:
BG PANEL INK MUTED GREEN MINT AMBER BLUE PURPLE PINK RED ORANGE YELLOW GREY, FONT HEAD MONO CODE_STYLE.
AMBER is reserved for warnings and security advisories in every style.
"""
import os

_STYLES = {
    # Bioluminescent Night: dark default for YouTube, Shorts and the Prof. Aufner channels.
    "brand": dict(
        BG="#121212", PANEL="#1E1E1E", INK="#E0E0E0", MUTED="#9AA0A6",
        GREEN="#4ADE80",   # Digital Fern: primary accent, active state, the "answer"
        MINT="#A7F3D0",    # Cyber-Mint: educational highlights, definitions
        AMBER="#F59E0B",   # Signal Amber: warnings and security advisories only
        BLUE="#60A5FA", PURPLE="#C084FC", PINK="#F472B6", RED="#F87171",
        ORANGE="#FB923C", YELLOW="#FDE68A", GREY="#6B7280",
        FONT="Inter", HEAD="Space Grotesk", MONO="JetBrains Mono NL", CODE_STYLE="github-dark",
    ),
    # Light school look (Source Sans 3, indigo and green from the school CD) for class material.
    "school": dict(
        BG="#FFFFFF", PANEL="#E6EBEF", INK="#111111", MUTED="#406A8A",
        GREEN="#4F8A6B", MINT="#6FA088", AMBER="#D97706",
        BLUE="#003863", PURPLE="#6A3DA3", PINK="#C2417A", RED="#C2263A",
        ORANGE="#C4552A", YELLOW="#B7791F", GREY="#809CB1",
        FONT="Source Sans 3", HEAD="Source Sans 3", MONO="JetBrains Mono NL", CODE_STYLE="friendly",
    ),
    # Plain: white page, neutral colours, for anything outside the two brands.
    "plain": dict(
        BG="#FFFFFF", PANEL="#F1F3F5", INK="#1F2430", MUTED="#5C6370",
        GREEN="#1F9D6B", MINT="#2A9D8F", AMBER="#E0A100",
        BLUE="#2A6FDB", PURPLE="#7048C8", PINK="#E06C9F", RED="#D6334A",
        ORANGE="#E8692C", YELLOW="#C99A00", GREY="#8A8F98",
        FONT="DejaVu Sans", HEAD="DejaVu Sans", MONO="JetBrains Mono NL", CODE_STYLE="default",
    ),
}


def _pick():
    name = os.environ.get("EV_STYLE")
    if not name:
        try:
            import script  # the project's script.py (cwd and sys.path hold the project root)
            name = getattr(script, "STYLE", "brand")
        except ImportError:
            name = "brand"
    if name not in _STYLES:
        raise SystemExit(f"unknown STYLE {name!r}; choose one of {sorted(_STYLES)}")
    return name


STYLE_NAME = _pick()
globals().update(_STYLES[STYLE_NAME])

LEAD = 0.15   # silence before narration (keep tiny: open on the hook)
TAIL = 0.9    # silence after narration
XFADE = 0.3   # fade-out at each scene end, seconds
