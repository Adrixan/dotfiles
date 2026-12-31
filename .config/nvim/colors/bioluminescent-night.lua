-- Bioluminescent Night
-- Generated from palette.json by build.py; edit the palette, not this file.
vim.cmd("highlight clear")
vim.o.background = "dark"
vim.g.colors_name = "bioluminescent-night"
local function hl(name, opts) vim.api.nvim_set_hl(0, name, opts) end
hl("Normal", { fg = "#E0E0E0", bg = "#121212" })
hl("NormalFloat", { fg = "#E0E0E0", bg = "#1E1E1E" })
hl("FloatBorder", { fg = "#3F4541", bg = "#1E1E1E" })
hl("FloatTitle", { fg = "#4ADE80", bg = "#1E1E1E", bold = true })
hl("Cursor", { fg = "#121212", bg = "#4ADE80" })
hl("CursorLine", { bg = "#1E1E1E" })
hl("CursorColumn", { bg = "#1E1E1E" })
hl("ColorColumn", { bg = "#1E1E1E" })
hl("LineNr", { fg = "#7F8A84" })
hl("CursorLineNr", { fg = "#4ADE80", bold = true })
hl("SignColumn", { bg = "#121212" })
hl("Folded", { fg = "#9BA59F", bg = "#1E1E1E" })
hl("FoldColumn", { fg = "#9BA59F" })
hl("NonText", { fg = "#3F4541" })
hl("Whitespace", { fg = "#3F4541" })
hl("EndOfBuffer", { fg = "#3F4541" })
hl("Visual", { fg = "#F5F7F6", bg = "#1D5C38" })
hl("Search", { fg = "#121212", bg = "#FCD34D" })
hl("IncSearch", { fg = "#121212", bg = "#F59E0B" })
hl("CurSearch", { fg = "#121212", bg = "#F59E0B" })
hl("MatchParen", { fg = "#4ADE80", bg = "#1D5C38", bold = true })
hl("Pmenu", { fg = "#E0E0E0", bg = "#1E1E1E" })
hl("PmenuSel", { fg = "#F5F7F6", bg = "#1D5C38" })
hl("PmenuSbar", { bg = "#2A2D2B" })
hl("PmenuThumb", { bg = "#3F4541" })
hl("WildMenu", { fg = "#F5F7F6", bg = "#1D5C38" })
hl("StatusLine", { fg = "#E0E0E0", bg = "#2A2D2B" })
hl("StatusLineNC", { fg = "#9BA59F", bg = "#1E1E1E" })
hl("TabLine", { fg = "#9BA59F", bg = "#1E1E1E" })
hl("TabLineSel", { fg = "#121212", bg = "#4ADE80", bold = true })
hl("TabLineFill", { bg = "#1E1E1E" })
hl("WinSeparator", { fg = "#3F4541" })
hl("Directory", { fg = "#4ADE80" })
hl("Title", { fg = "#4ADE80", bold = true })
hl("ModeMsg", { fg = "#4ADE80" })
hl("MoreMsg", { fg = "#4ADE80" })
hl("Question", { fg = "#4ADE80" })
hl("WarningMsg", { fg = "#F59E0B" })
hl("ErrorMsg", { fg = "#F87171" })
hl("SpecialKey", { fg = "#9BA59F" })
hl("Conceal", { fg = "#9BA59F" })
hl("QuickFixLine", { bg = "#24372C" })
hl("Comment", { fg = "#9BA59F", italic = true })
hl("Constant", { fg = "#DCC4F0" })
hl("String", { fg = "#A7F3D0" })
hl("Character", { fg = "#A7F3D0" })
hl("Identifier", { fg = "#E0E0E0" })
hl("Function", { fg = "#7DB7E8" })
hl("Statement", { fg = "#4ADE80" })
hl("Keyword", { fg = "#4ADE80" })
hl("Operator", { fg = "#C9D1CC" })
hl("PreProc", { fg = "#C4A1E0" })
hl("Type", { fg = "#5EC9B5" })
hl("Special", { fg = "#FCD34D" })
hl("Delimiter", { fg = "#C9D1CC" })
hl("Underlined", { fg = "#4ADE80", underline = true })
hl("Error", { fg = "#F87171" })
hl("Todo", { fg = "#121212", bg = "#F59E0B", bold = true })
hl("DiffAdd", { bg = "#24372C" })
hl("DiffChange", { bg = "#27333D" })
hl("DiffDelete", { fg = "#F87171", bg = "#342020" })
hl("DiffText", { bg = "#3D5468" })
hl("Added", { fg = "#4ADE80" })
hl("Changed", { fg = "#7DB7E8" })
hl("Removed", { fg = "#F87171" })
hl("DiagnosticError", { fg = "#F87171" })
hl("DiagnosticWarn", { fg = "#F59E0B" })
hl("DiagnosticInfo", { fg = "#7DB7E8" })
hl("DiagnosticHint", { fg = "#9BA59F" })
hl("DiagnosticOk", { fg = "#4ADE80" })
hl("SpellBad", { undercurl = true, sp = "#F87171" })
hl("SpellCap", { undercurl = true, sp = "#F59E0B" })
hl("SpellRare", { undercurl = true, sp = "#7DB7E8" })
hl("SpellLocal", { undercurl = true, sp = "#7DB7E8" })
vim.g.terminal_color_0 = "#2A2D2B"
vim.g.terminal_color_1 = "#F87171"
vim.g.terminal_color_2 = "#4ADE80"
vim.g.terminal_color_3 = "#F59E0B"
vim.g.terminal_color_4 = "#7DB7E8"
vim.g.terminal_color_5 = "#C4A1E0"
vim.g.terminal_color_6 = "#5EC9B5"
vim.g.terminal_color_7 = "#C9D1CC"
vim.g.terminal_color_8 = "#7F8A84"
vim.g.terminal_color_9 = "#FCA5A5"
vim.g.terminal_color_10 = "#86EFAC"
vim.g.terminal_color_11 = "#FCD34D"
vim.g.terminal_color_12 = "#A9D3F5"
vim.g.terminal_color_13 = "#DCC4F0"
vim.g.terminal_color_14 = "#A7F3D0"
vim.g.terminal_color_15 = "#F5F7F6"
