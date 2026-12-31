#!/usr/bin/env python3
"""Generate every theme file in theme/ from palette.json. Standard library only.

Usage: build.py          write the files
       build.py --check  verify contrast and that the committed files match the palette
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "palette.json").read_text())
UI, ANSI, FONTS = P["ui"], P["ansi"], P["fonts"]
NAME, ID = P["name"], P["id"]
ANSI_ORDER = list(ANSI)
NOTE = "Generated from palette.json by build.py; edit the palette, not this file."


def rgb(value: str) -> tuple[int, int, int]:
    return tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))


def dec(value: str) -> str:
    return ",".join(map(str, rgb(value)))


def mix(a: str, b: str, share: float) -> str:
    """share of a over b"""
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02X}" for x, y in zip(rgb(a), rgb(b)))


def luminance(value: str) -> float:
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb(value))]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------- KDE Plasma

def kde_colors(with_effects: bool = True) -> str:
    # Plasma paints the hovered menu entry with the button focus colour at 80 % and keeps light text on it
    button_focus = UI["primary"] if with_effects else UI["highlight_fill"]

    def group(name: str, normal: str, alternate: str, selected: bool = False) -> str:
        accent = UI["secondary"] if selected else UI["primary"]
        keys = {
            "BackgroundAlternate": alternate, "BackgroundNormal": normal,
            "DecorationFocus": button_focus if name == "Button" else UI["primary"], "DecorationHover": UI["primary"],
            "ForegroundActive": accent, "ForegroundInactive": UI["secondary"] if selected else UI["muted"],
            "ForegroundLink": accent,
            "ForegroundNegative": ANSI["bright_red"] if selected else UI["error"],
            "ForegroundNeutral": ANSI["bright_yellow"] if selected else UI["alert"],
            "ForegroundNormal": UI["bright"] if selected else UI["text"],
            "ForegroundPositive": accent,
            "ForegroundVisited": ANSI["bright_magenta"] if selected else UI["visited"],
        }
        return f"[Colors:{name}]\n" + "".join(f"{k}={dec(v)}\n" for k, v in keys.items())

    alt_row = mix(UI["panel"], UI["base"], 0.5)
    head = "" if not with_effects else f"""[ColorEffects:Disabled]
Color={dec(UI['border'])}
ColorAmount=0
ColorEffect=0
ContrastAmount=0.6
ContrastEffect=1
IntensityAmount=0.05
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color={dec(UI['border'])}
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

"""
    groups = "\n".join([
        group("Button", UI["raised"], UI["selection"]),
        group("Complementary", UI["base"], UI["panel"]),
        group("Header", UI["panel"], UI["base"]),
        group("Header][Inactive", UI["base"], UI["panel"]),
        group("Selection", UI["selection"], UI["selection_idle"], True),
        group("Tooltip", UI["raised"], UI["panel"]),
        group("View", UI["base"], alt_row),
        group("Window", UI["panel"], UI["raised"]),
    ])
    return f"""# {NOTE}
{head}{groups}
[General]
ColorScheme=BioluminescentNight
Name={NAME}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={dec(UI['panel'])}
activeBlend={dec(UI['text'])}
activeForeground={dec(UI['text'])}
inactiveBackground={dec(UI['base'])}
inactiveBlend={dec(UI['muted'])}
inactiveForeground={dec(UI['muted'])}
"""


def plugin(description: str, **extra) -> str:
    body = {"KPlugin": {"Authors": [{"Name": "Peter Aufner"}], "Description": description, "Id": ID,
                        "License": "MIT", "Name": NAME, "Version": "1.0"}, **extra}
    return json.dumps(body, indent=4) + "\n"


LOOK_DEFAULTS = f"""[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme=BioluminescentNight

[kdeglobals][Icons]
Theme=breeze-dark

[plasmarc][Theme]
name={ID}

[Wallpaper]
Image={ID}

[kcminputrc][Mouse]
cursorTheme=breeze_cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.breeze
theme=Breeze

[ksplashrc][KSplash]
Engine=none
Theme=None
"""


def konsole_colors() -> str:
    out = [f"# {NOTE}", "[General]", f"Description={NAME}", "Opacity=1", "Blur=false", ""]
    pairs = {"Background": UI["base"], "BackgroundFaint": UI["base"], "BackgroundIntense": UI["panel"],
             "Foreground": UI["text"], "ForegroundFaint": UI["muted"], "ForegroundIntense": UI["bright"]}
    for i in range(8):
        normal, bright = ANSI[ANSI_ORDER[i]], ANSI[ANSI_ORDER[i + 8]]
        pairs |= {f"Color{i}": normal, f"Color{i}Faint": mix(normal, UI["base"], 0.7), f"Color{i}Intense": bright}
    for name, value in pairs.items():
        out += [f"[{name}]", f"Color={dec(value)}", ""]
    return "\n".join(out)


KONSOLE_PROFILE = f"""[Appearance]
ColorScheme=BioluminescentNight
Font={FONTS['mono']},@MONO_SIZE@,-1,5,400,0,0,0,0,0,0,0,0,0,0,1
UseFontLineChararacters=true

[Cursor Options]
CursorShape=0
CustomCursorColor={dec(UI['primary'])}
CustomCursorTextColor={dec(UI['base'])}
UseCustomCursorColor=true

[General]
Name={NAME}
Parent=FALLBACK/
"""


def kate_theme() -> str:
    t, m, a = UI["text"], UI["muted"], ANSI

    def style(color: str, selected: str = UI["bright"], **more) -> dict:
        return {"text-color": color, "selected-text-color": selected, **more}

    styles = {
        "Normal": style(t), "Keyword": style(a["green"], bold=True), "Function": style(a["blue"]),
        "Variable": style(t), "ControlFlow": style(a["green"], bold=True), "Operator": style(a["white"]),
        "BuiltIn": style(a["cyan"]), "Extension": style(a["cyan"]), "Preprocessor": style(a["magenta"]),
        "Attribute": style(a["cyan"]), "Char": style(a["bright_cyan"]), "SpecialChar": style(a["bright_yellow"]),
        "String": style(a["bright_cyan"]), "VerbatimString": style(a["bright_cyan"]),
        "SpecialString": style(a["bright_cyan"]), "Import": style(a["magenta"]), "DataType": style(a["blue"]),
        "DecVal": style(a["bright_magenta"]), "BaseN": style(a["bright_magenta"]), "Float": style(a["bright_magenta"]),
        "Constant": style(a["bright_magenta"]), "Comment": style(m, italic=True), "Documentation": style(m),
        "Annotation": style(a["cyan"]), "CommentVar": style(a["white"]), "RegionMarker": style(a["blue"]),
        "Information": style(a["blue"]), "Warning": style(a["yellow"]), "Alert": style(a["yellow"], bold=True),
        "Others": style(a["cyan"]), "Error": style(a["red"], underline=True),
    }
    editor = {
        "BackgroundColor": UI["base"], "CodeFolding": UI["selection_idle"], "BracketMatching": UI["selection"],
        "CurrentLine": UI["panel"], "IconBorder": UI["base"], "IndentationLine": UI["raised"],
        "LineNumbers": a["bright_black"], "CurrentLineNumber": UI["primary"], "MarkBookmark": UI["info"],
        "MarkBreakpointActive": UI["error"], "MarkBreakpointReached": UI["alert"],
        "MarkBreakpointDisabled": UI["visited"], "MarkExecution": UI["muted"], "MarkWarning": UI["alert"],
        "MarkError": UI["error"], "ModifiedLines": UI["alert"], "ReplaceHighlight": UI["selection"],
        "SavedLines": UI["primary"], "SearchHighlight": mix(UI["alert"], UI["base"], 0.4),
        "TextSelection": UI["selection"], "Separator": UI["border"], "SpellChecking": UI["error"],
        "TabMarker": UI["border"], "TemplateBackground": UI["panel"], "TemplatePlaceholder": UI["selection_idle"],
        "TemplateFocusedPlaceholder": UI["selection"], "TemplateReadOnlyPlaceholder": UI["raised"],
        "WordWrapMarker": UI["raised"],
    }
    return json.dumps({"_comments": [NOTE], "metadata": {
        "copyright": ["SPDX-FileCopyrightText: 2026 Peter Aufner"], "license": "SPDX-License-Identifier: MIT",
        "name": NAME, "revision": 1}, "text-styles": styles, "editor-colors": editor}, indent=4) + "\n"


# ---------------------------------------------------------------- GTK

def gtk_colors() -> str:
    """Same names that KDE's GTK integration writes, so Breeze GTK looks right without a Plasma session."""
    b, p, r, l, t, m = (UI[k] for k in ("base", "panel", "raised", "border", "text", "muted"))
    fern, sel, idle = UI["primary"], UI["selection"], UI["selection_idle"]
    off = mix(t, p, 0.4)
    c = {"borders": l, "content_view_bg": b, "insensitive_base_color": b, "insensitive_base_fg_color": off,
         "insensitive_bg_color": p, "insensitive_borders": r, "insensitive_fg_color": off,
         "insensitive_selected_bg_color": p, "insensitive_selected_fg_color": off,
         "insensitive_unfocused_bg_color": p, "insensitive_unfocused_fg_color": off,
         "insensitive_unfocused_selected_bg_color": p, "insensitive_unfocused_selected_fg_color": off,
         "link_color": fern, "link_visited_color": UI["visited"], "theme_base_color": b, "theme_bg_color": p,
         "theme_fg_color": t, "theme_text_color": t, "theme_header_background": p,
         "theme_header_background_backdrop": b, "theme_header_background_light": p,
         "theme_hovering_selected_bg_color": sel, "theme_selected_bg_color": sel,
         "theme_selected_fg_color": UI["bright"], "theme_titlebar_background": p,
         "theme_titlebar_background_backdrop": b, "theme_titlebar_background_light": p,
         "theme_unfocused_base_color": b, "theme_unfocused_bg_color": p, "theme_unfocused_fg_color": t,
         "theme_unfocused_selected_bg_color": idle, "theme_unfocused_selected_bg_color_alt": idle,
         "theme_unfocused_selected_fg_color": t, "theme_unfocused_text_color": t,
         "theme_unfocused_view_bg_color": b, "theme_unfocused_view_text_color": m,
         "theme_view_active_decoration_color": fern, "theme_view_hover_decoration_color": fern,
         "tooltip_background": r, "tooltip_border": l, "tooltip_text": t,
         "unfocused_borders": l, "unfocused_insensitive_borders": r}
    for name, color in (("error_color", UI["error"]), ("success_color", fern), ("warning_color", UI["alert"])):
        dim = mix(color, p, 0.35)
        c |= {name: color, f"{name}_backdrop": color, f"{name}_insensitive": dim, f"{name}_insensitive_backdrop": dim}
    c |= {"theme_button_background_normal": r, "theme_button_background_backdrop": r,
          "theme_button_background_insensitive": p, "theme_button_background_backdrop_insensitive": p}
    for part in ("focus", "hover"):
        for state, color in (("", fern), ("_backdrop", fern), ("_insensitive", idle), ("_backdrop_insensitive", idle)):
            c[f"theme_button_decoration_{part}{state}"] = color
    for state, color in (("active", UI["bright"]), ("active_backdrop", t), ("active_insensitive", off),
                         ("active_backdrop_insensitive", off), ("normal", t), ("backdrop", t), ("insensitive", off),
                         ("backdrop_insensitive", off)):
        c[f"theme_button_foreground_{state}"] = color
    for area in ("header", "titlebar"):
        c |= {f"theme_{area}_foreground": t, f"theme_{area}_foreground_backdrop": m,
              f"theme_{area}_foreground_insensitive": m, f"theme_{area}_foreground_insensitive_backdrop": m}
    return "".join(f"@define-color {k}_breeze {v.lower()};\n" for k, v in sorted(c.items()))


def gtk4_extra() -> str:
    pairs = {"accent-bg-color": UI["primary"], "accent-fg-color": UI["base"], "accent-color": UI["primary"],
             "destructive-bg-color": UI["error"], "destructive-fg-color": UI["base"], "destructive-color": UI["error"],
             "success-bg-color": UI["primary"], "success-fg-color": UI["base"], "success-color": UI["primary"],
             "warning-bg-color": UI["alert"], "warning-fg-color": UI["base"], "warning-color": UI["alert"],
             "error-bg-color": UI["error"], "error-fg-color": UI["base"], "error-color": UI["error"],
             "window-bg-color": UI["base"], "window-fg-color": UI["text"], "view-bg-color": UI["base"],
             "view-fg-color": UI["text"], "headerbar-bg-color": UI["panel"], "headerbar-fg-color": UI["text"],
             "headerbar-backdrop-color": UI["base"], "sidebar-bg-color": UI["panel"], "sidebar-fg-color": UI["text"],
             "sidebar-backdrop-color": UI["base"], "card-bg-color": UI["panel"], "card-fg-color": UI["text"],
             "dialog-bg-color": UI["panel"], "dialog-fg-color": UI["text"], "popover-bg-color": UI["raised"],
             "popover-fg-color": UI["text"], "thumbnail-bg-color": UI["panel"], "thumbnail-fg-color": UI["text"]}
    named = "".join(f"@define-color {k.replace('-', '_')} {v};\n" for k, v in pairs.items())
    root = "".join(f"  --{k}: {v};\n" for k, v in pairs.items())
    return f"/* {NOTE}\n   libadwaita reads the variables since 1.6 and the named colours before that. */\n{named}\n:root {{\n{root}}}\n"


# ---------------------------------------------------------------- terminal tools

LS_COLORS = ":".join([
    "rs=0", "di=1;32", "ln=36", "mh=0", "pi=33", "so=35", "do=35", "bd=33;1", "cd=33;1", "or=31;1", "mi=31",
    "su=30;43", "sg=30;43", "ca=0", "tw=30;43", "ow=33", "st=1;32", "ex=1;97",
    *(f"*.{e}=35" for e in "7z bz2 deb gz rar rpm tar tgz xz zip zst iso apk jar".split()),
    *(f"*.{e}=34" for e in "avif gif jpeg jpg png svg webp tiff heic mkv mp4 webm mov mp3 flac ogg opus wav m4a".split()),
    *(f"*.{e}=96" for e in "md pdf typ tex docx odt epub".split()),
    *(f"*.{e}=90" for e in "bak log old orig swp tmp".split()),
])


def fzf_colors() -> str:
    c = {"fg": UI["text"], "bg": "-1", "hl": UI["primary"], "fg+": UI["bright"], "bg+": UI["selection_idle"],
         "hl+": UI["primary"], "gutter": "-1", "border": UI["border"], "header": UI["muted"], "info": UI["muted"],
         "marker": UI["primary"], "pointer": UI["primary"], "prompt": UI["primary"], "spinner": UI["muted"],
         "query": UI["text"], "separator": UI["border"], "scrollbar": UI["border"], "label": UI["muted"]}
    return ",".join(f"{k}:{v}" for k, v in c.items())


def zsh_theme() -> str:
    vt = "".join(f"\\e]P{i:X}{ANSI[n][1:]}" for i, n in enumerate(ANSI_ORDER))
    vt = vt.replace(f"\\e]P0{ANSI['black'][1:]}", f"\\e]P0{UI['base'][1:]}").replace(
        f"\\e]P7{ANSI['white'][1:]}", f"\\e]P7{UI['text'][1:]}")
    return f"""# {NAME}: colours for zsh and the tools it starts.
# {NOTE}
# Colours are the 16 terminal colours, so they follow the terminal's own palette (Konsole, Termux, SSH).
[[ -e ${{XDG_STATE_HOME:-$HOME/.local/state}}/{ID}/off ]] && return 0

# Text console: load the palette into the virtual terminal (grml overrides TERM, so check the tty).
if [[ ${{TTY:-}} == /dev/tty<-> ]]; then
  print -n '{vt}'
  clear
fi

# grml prompt: user green, root amber, host grey, path plain, git branch mint.
if (( EUID == 0 )); then
  zstyle ':prompt:grml:*:items:user' pre '%B%F{{yellow}}'
else
  zstyle ':prompt:grml:*:items:user' pre '%B%F{{green}}'
fi
zstyle ':prompt:grml:*:items:user' post '%f%b'
zstyle ':prompt:grml:*:items:at' pre '%F{{8}}'
zstyle ':prompt:grml:*:items:at' post '%f'
zstyle ':prompt:grml:*:items:host' pre '%F{{8}}'
zstyle ':prompt:grml:*:items:host' post '%f'
zstyle ':prompt:grml:*:items:path' pre '%B%F{{15}}'
zstyle ':prompt:grml:*:items:path' post '%f%b'
zstyle ':prompt:grml:*:items:percent' pre '%F{{green}}'
zstyle ':prompt:grml:*:items:percent' post '%f'
zstyle ':prompt:grml:*:items:rc' pre '%B%F{{red}}'
zstyle ':prompt:grml:*:items:rc' post '%f%b'
zstyle ':vcs_info:*' formats '%F{{8}}on%f %F{{14}}%b%f '
zstyle ':vcs_info:*' actionformats '%F{{8}}on%f %F{{14}}%b%f %F{{yellow}}%a%f '

export LS_COLORS='{LS_COLORS}'
zstyle ':completion:*:default' list-colors ${{(s.:.)LS_COLORS}} 'ma=1;30;42'
zstyle ':completion:*:descriptions' format '%F{{8}}%d%f'
zstyle ':completion:*:warnings' format '%F{{yellow}}no match for:%f %d'

export GREP_COLORS='mt=1;32:fn=36:ln=90:bn=90:se=90'
export JQ_COLORS='0;90:0;33:0;32:0;35:0;96:1;37:1;37:0;34'
export FZF_DEFAULT_OPTS="${{FZF_DEFAULT_OPTS:-}} --color={fzf_colors()}"

# man and less: headings green, underlined words mint, search hits black on amber
export LESS_TERMCAP_mb=$'\\e[1;33m' LESS_TERMCAP_md=$'\\e[1;32m' LESS_TERMCAP_me=$'\\e[0m'
export LESS_TERMCAP_us=$'\\e[4;96m' LESS_TERMCAP_ue=$'\\e[0m'
export LESS_TERMCAP_so=$'\\e[30;43m' LESS_TERMCAP_se=$'\\e[0m'
"""


def zellij_theme() -> str:
    def block(name: str, base: str, bg: str, e: tuple[str, str, str, str]) -> str:
        rows = [f'            base "{base}"', f'            background "{bg}"']
        rows += [f'            emphasis_{i} "{v}"' for i, v in enumerate(e)]
        return f"        {name} {{\n" + "\n".join(rows) + "\n        }\n"

    t, base, panel, raised = UI["text"], UI["base"], UI["panel"], UI["raised"]
    fern, mint, amber, blue = UI["primary"], UI["secondary"], UI["alert"], UI["info"]
    normal, dark = (fern, mint, blue, amber), (UI["selection"], UI["selection"], base, base)
    out = [
        block("text_unselected", t, panel, normal), block("text_selected", UI["bright"], UI["selection"], (mint,) * 4),
        block("ribbon_unselected", t, raised, normal), block("ribbon_selected", base, fern, dark),
        block("table_title", fern, base, normal), block("table_cell_unselected", t, base, normal),
        block("table_cell_selected", UI["bright"], UI["selection"], (mint,) * 4),
        block("list_unselected", t, base, normal), block("list_selected", UI["bright"], UI["selection"], (mint,) * 4),
        block("frame_unselected", UI["border"], base, normal), block("frame_selected", fern, base, normal),
        block("frame_highlight", amber, base, (amber,) * 4), block("exit_code_success", fern, base, normal),
        block("exit_code_error", UI["error"], base, (amber,) * 4),
    ]
    players = [fern, blue, ANSI["magenta"], amber, ANSI["cyan"], ANSI["red"], mint, ANSI["bright_blue"],
               ANSI["bright_magenta"], ANSI["bright_yellow"]]
    rows = "".join(f'            player_{i} "{c}"\n' for i, c in enumerate(players, 1))
    out.append(f"        multiplayer_user_colors {{\n{rows}        }}\n")
    return f"// {NOTE}\nthemes {{\n    {ID} {{\n{''.join(out)}    }}\n}}\n"


def nvim_theme() -> str:
    a = ANSI
    groups = {
        "Normal": (UI["text"], UI["base"]), "NormalFloat": (UI["text"], UI["panel"]),
        "FloatBorder": (UI["border"], UI["panel"]), "FloatTitle": (UI["primary"], UI["panel"], "bold"),
        "Cursor": (UI["base"], UI["primary"]), "CursorLine": (None, UI["panel"]), "CursorColumn": (None, UI["panel"]),
        "ColorColumn": (None, UI["panel"]), "LineNr": (a["bright_black"], None),
        "CursorLineNr": (UI["primary"], None, "bold"), "SignColumn": (None, UI["base"]),
        "Folded": (UI["muted"], UI["panel"]), "FoldColumn": (UI["muted"], None), "NonText": (UI["border"], None),
        "Whitespace": (UI["border"], None), "EndOfBuffer": (UI["border"], None),
        "Visual": (UI["bright"], UI["selection"]), "Search": (UI["base"], a["bright_yellow"]),
        "IncSearch": (UI["base"], UI["alert"]), "CurSearch": (UI["base"], UI["alert"]),
        "MatchParen": (UI["primary"], UI["selection"], "bold"), "Pmenu": (UI["text"], UI["panel"]),
        "PmenuSel": (UI["bright"], UI["selection"]), "PmenuSbar": (None, UI["raised"]), "PmenuThumb": (None, UI["border"]),
        "WildMenu": (UI["bright"], UI["selection"]), "StatusLine": (UI["text"], UI["raised"]),
        "StatusLineNC": (UI["muted"], UI["panel"]), "TabLine": (UI["muted"], UI["panel"]),
        "TabLineSel": (UI["base"], UI["primary"], "bold"), "TabLineFill": (None, UI["panel"]),
        "WinSeparator": (UI["border"], None), "Directory": (UI["primary"], None), "Title": (UI["primary"], None, "bold"),
        "ModeMsg": (UI["primary"], None), "MoreMsg": (UI["primary"], None), "Question": (UI["primary"], None),
        "WarningMsg": (UI["alert"], None), "ErrorMsg": (UI["error"], None), "SpecialKey": (UI["muted"], None),
        "Conceal": (UI["muted"], None), "QuickFixLine": (None, UI["selection_idle"]),
        "Comment": (UI["muted"], None, "italic"), "Constant": (a["bright_magenta"], None),
        "String": (a["bright_cyan"], None), "Character": (a["bright_cyan"], None), "Identifier": (UI["text"], None),
        "Function": (a["blue"], None), "Statement": (a["green"], None), "Keyword": (a["green"], None),
        "Operator": (a["white"], None), "PreProc": (a["magenta"], None), "Type": (a["cyan"], None),
        "Special": (a["bright_yellow"], None), "Delimiter": (a["white"], None), "Underlined": (UI["primary"], None, "underline"),
        "Error": (UI["error"], None), "Todo": (UI["base"], UI["alert"], "bold"),
        "DiffAdd": (None, UI["selection_idle"]), "DiffChange": (None, mix(UI["info"], UI["base"], 0.2)),
        "DiffDelete": (UI["error"], mix(UI["error"], UI["base"], 0.15)), "DiffText": (None, mix(UI["info"], UI["base"], 0.4)),
        "Added": (UI["primary"], None), "Changed": (UI["info"], None), "Removed": (UI["error"], None),
        "DiagnosticError": (UI["error"], None), "DiagnosticWarn": (UI["alert"], None),
        "DiagnosticInfo": (UI["info"], None), "DiagnosticHint": (UI["muted"], None), "DiagnosticOk": (UI["primary"], None),
        "SpellBad": (None, None, "undercurl", UI["error"]), "SpellCap": (None, None, "undercurl", UI["alert"]),
        "SpellRare": (None, None, "undercurl", UI["info"]), "SpellLocal": (None, None, "undercurl", UI["info"]),
    }
    rows = []
    for name, (fg, bg, *more) in groups.items():
        parts = [f'fg = "{fg}"'] * bool(fg) + [f'bg = "{bg}"'] * bool(bg)
        parts += [f"{more[0]} = true"] if more else []
        parts += [f'sp = "{more[1]}"'] if len(more) > 1 else []
        rows.append(f'hl("{name}", {{ {", ".join(parts)} }})')
    term = "\n".join(f'vim.g.terminal_color_{i} = "{ANSI[n]}"' for i, n in enumerate(ANSI_ORDER))
    return f"""-- {NAME}
-- {NOTE}
vim.cmd("highlight clear")
vim.o.background = "dark"
vim.g.colors_name = "{ID}"
local function hl(name, opts) vim.api.nvim_set_hl(0, name, opts) end
{chr(10).join(rows)}
{term}
"""


def lightline_theme() -> str:
    # lightline maps "-" to "_" in the scheme name; cterm values are the nearest 256 colours
    def pair(fg: str, bg: str) -> str:
        return f"['{fg}', '{bg}', {xterm(fg)}, {xterm(bg)}]"

    rows = [f"\" {NOTE}", "let s:p = {'normal': {}, 'inactive': {}, 'insert': {}, 'replace': {}, 'visual': {}, 'tabline': {}}"]
    for mode, color in (("normal", UI["primary"]), ("insert", UI["info"]), ("visual", UI["visited"]), ("replace", UI["error"])):
        rows.append(f"let s:p.{mode}.left = [{pair(UI['base'], color)}, {pair(UI['text'], UI['raised'])}]")
    rows += [
        f"let s:p.normal.middle = [{pair(UI['muted'], UI['panel'])}]",
        f"let s:p.normal.right = [{pair(UI['text'], UI['raised'])}, {pair(UI['muted'], UI['panel'])}]",
        f"let s:p.normal.error = [{pair(UI['base'], UI['error'])}]",
        f"let s:p.normal.warning = [{pair(UI['base'], UI['alert'])}]",
        *(f"let s:p.inactive.{s} = [{pair(UI['muted'], UI['panel'])}]" for s in ("left", "middle", "right")),
        f"let s:p.tabline.left = [{pair(UI['muted'], UI['panel'])}]",
        f"let s:p.tabline.tabsel = [{pair(UI['base'], UI['primary'])}]",
        f"let s:p.tabline.middle = [{pair(UI['muted'], UI['panel'])}]",
        f"let s:p.tabline.right = [{pair(UI['text'], UI['raised'])}]",
        f"let g:lightline#colorscheme#{ID.replace('-', '_')}#palette = s:p",
    ]
    return "\n".join(rows) + "\n"


def xterm(value: str) -> int:
    levels = (0, 95, 135, 175, 215, 255)
    cube = {16 + 36 * r + 6 * g + b: (levels[r], levels[g], levels[b]) for r in range(6) for g in range(6) for b in range(6)}
    cube |= {232 + i: (8 + 10 * i,) * 3 for i in range(24)}
    return min(cube, key=lambda i: sum((x - y) ** 2 for x, y in zip(cube[i], rgb(value))))


def termux_colors() -> str:
    rows = [f"# {NAME}. {NOTE}", f"background={UI['base']}", f"foreground={UI['text']}", f"cursor={UI['primary']}"]
    return "\n".join(rows + [f"color{i}={ANSI[n]}" for i, n in enumerate(ANSI_ORDER)]) + "\n"


# ---------------------------------------------------------------- Obsidian, Firefox

def obsidian_css() -> str:
    a = ANSI
    colors = "".join(f"  --color-{n}: {a[k]};\n  --color-{n}-rgb: {dec(a[k])};\n" for n, k in (
        ("red", "red"), ("orange", "yellow"), ("yellow", "bright_yellow"), ("green", "green"), ("cyan", "cyan"),
        ("blue", "blue"), ("purple", "magenta"), ("pink", "bright_red")))
    return f"""/* {NOTE} */
body {{
  --font-interface-theme: "{FONTS['body']}";
  --font-text-theme: "{FONTS['body']}";
  --font-monospace-theme: "{FONTS['mono']}";
  --h1-font: "{FONTS['heading']}", var(--font-text);
  --h2-font: "{FONTS['heading']}", var(--font-text);
  --h3-font: "{FONTS['heading']}", var(--font-text);
  --inline-title-font: "{FONTS['heading']}", var(--font-text);
}}
.theme-dark {{
  --accent-h: 142;
  --accent-s: 69%;
  --accent-l: 58%;
  --background-primary: {UI['base']};
  --background-primary-alt: {UI['panel']};
  --background-secondary: {UI['panel']};
  --background-secondary-alt: {UI['base']};
  --background-modifier-border: {UI['raised']};
  --background-modifier-border-hover: {UI['border']};
  --background-modifier-border-focus: {UI['primary']};
  --titlebar-background: {UI['base']};
  --titlebar-background-focused: {UI['panel']};
  --text-normal: {UI['text']};
  --text-muted: {UI['muted']};
  --text-faint: {a['bright_black']};
  --text-accent: {UI['primary']};
  --text-accent-hover: {a['bright_green']};
  --text-on-accent: {UI['base']};
  --text-warning: {UI['alert']};
  --text-error: {UI['error']};
  --text-success: {UI['primary']};
  --text-selection: {UI['selection']};
  --text-highlight-bg: {mix(UI['alert'], UI['base'], 0.35)};
  --interactive-accent: {UI['primary']};
  --interactive-accent-hover: {a['bright_green']};
  --link-color: {UI['primary']};
  --link-external-color: {UI['primary']};
{colors}}}
"""


def firefox_css() -> str:
    return f"""/* {NOTE} */
@media (prefers-color-scheme: dark) {{
  :root {{
    --toolbox-bgcolor: {UI['base']} !important;
    --toolbox-bgcolor-inactive: {UI['base']} !important;
    --lwt-accent-color: {UI['base']} !important;
    --lwt-accent-color-inactive: {UI['base']} !important;
    --lwt-text-color: {UI['text']} !important;
    --toolbar-bgcolor: {UI['panel']} !important;
    --toolbar-color: {UI['text']} !important;
    --tab-selected-bgcolor: {UI['panel']} !important;
    --tab-selected-textcolor: {UI['bright']} !important;
    --toolbar-field-background-color: {UI['base']} !important;
    --toolbar-field-color: {UI['text']} !important;
    --toolbar-field-focus-background-color: {UI['base']} !important;
    --toolbar-field-focus-border-color: {UI['primary']} !important;
    --focus-outline-color: {UI['primary']} !important;
    --color-accent-primary: {UI['primary']} !important;
    --color-accent-primary-hover: {ANSI['bright_green']} !important;
    --color-accent-primary-active: {UI['secondary']} !important;
    --button-text-color-primary: {UI['base']} !important;
    --arrowpanel-background: {UI['panel']} !important;
    --arrowpanel-color: {UI['text']} !important;
    --arrowpanel-border-color: {UI['border']} !important;
    --sidebar-background-color: {UI['base']} !important;
    --sidebar-text-color: {UI['text']} !important;
  }}
  #navigator-toolbox {{ background-color: {UI['base']} !important; }}
  #nav-bar, #PersonalToolbar {{ background-color: {UI['panel']} !important; }}
  .tab-background[selected] {{ background: {UI['panel']} !important; outline-color: {UI['border']} !important; }}
}}
"""


FILES = {
    "plasma/BioluminescentNight.colors": kde_colors,
    f"plasma/desktoptheme/{ID}/colors": lambda: kde_colors(False),
    f"plasma/desktoptheme/{ID}/metadata.json": lambda: plugin("Colours for the Plasma panel and widgets", **{"X-Plasma-API": "5.0"}),
    f"plasma/desktoptheme/{ID}/plasmarc": lambda: "[AdaptiveTransparency]\nenabled=true\n",
    f"plasma/look-and-feel/{ID}/metadata.json": lambda: plugin("Dark theme with fern green accents", KPackageStructure="Plasma/LookAndFeel"),
    f"plasma/look-and-feel/{ID}/contents/defaults": lambda: LOOK_DEFAULTS,
    f"plasma/wallpaper/{ID}/metadata.json": lambda: plugin("Contour map with a trail to the summit", KPackageStructure="Wallpaper/Images"),
    "konsole/BioluminescentNight.colorscheme": konsole_colors,
    f"konsole/{NAME}.profile": lambda: KONSOLE_PROFILE,
    f"kate/{ID}.theme": kate_theme,
    "gtk/colors.css": gtk_colors,
    f"gtk/{ID}-gtk4.css": gtk4_extra,
    f"zellij/{ID}.kdl": zellij_theme,
    "termux/colors.properties": termux_colors,
    f"obsidian/{ID}.css": obsidian_css,
    f"firefox/{ID}.css": firefox_css,
}
# read in place by their programs, so they live at their final path in the dotfiles
HOME_FILES = {
    ".config/zsh/theme": zsh_theme,
    f".config/nvim/colors/{ID}.lua": nvim_theme,
    f".config/nvim/autoload/lightline/colorscheme/{ID.replace('-', '_')}.vim": lightline_theme,
}


def outputs() -> dict[Path, str]:
    home = HERE.parents[2]
    return {HERE / "theme" / k: f() for k, f in FILES.items()} | {home / k: f() for k, f in HOME_FILES.items()}


def check() -> list[str]:
    problems = []
    surfaces = [UI["base"], UI["panel"], UI["raised"]]
    pairs = [(UI[k], s, 4.5, k) for k in ("text", "muted", "primary", "secondary", "alert", "error", "info", "visited") for s in surfaces]
    pairs += [(v, UI["base"], 4.5, k) for k, v in ANSI.items() if k != "black"]
    pairs += [(UI[k], UI["selection"], 4.5, f"{k} on selection") for k in ("bright", "text", "secondary")]
    pairs += [(UI["text"], UI["selection_idle"], 4.5, "text on idle selection"), (UI["base"], UI["primary"], 4.5, "text on primary"),
              (UI["base"], UI["alert"], 4.5, "text on alert"), (UI["base"], UI["error"], 4.5, "text on error")]
    pairs += [(UI["text"], mix(UI["highlight_fill"], UI["panel"], 0.8), 4.5, "text on menu highlight"),
              (UI["highlight_fill"], UI["panel"], 3.0, "highlight against panel")]
    for fg, bg, need, label in pairs:
        ratio = contrast(fg, bg)
        if ratio < need:
            problems.append(f"contrast {label}: {fg} on {bg} is {ratio:.2f}, needs {need}")
    lowest = min(contrast(f, b) for f, b, _, _ in pairs)
    print(f"contrast: {len(pairs)} pairs, lowest {lowest:.2f}:1")
    for path, text in outputs().items():
        if not path.is_file() or path.read_text() != text:
            problems.append(f"out of date: {path}")
    return problems


def main() -> int:
    if sys.argv[1:] == ["--check"]:
        problems = check()
        print("\n".join(problems) or "all files match the palette")
        return bool(problems)
    for path, text in outputs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    print(f"{len(outputs())} files written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
