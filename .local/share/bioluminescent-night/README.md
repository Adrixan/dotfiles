# Bioluminescent Night
One palette (`palette.json`) themes KDE Plasma, Qt and GTK apps, Konsole, zsh, fzf, zellij, Neovim, Kate, Firefox, Obsidian, Termux and the Android system colours.

## Use
- `brand-theme apply`: save the current settings once, then apply the theme (workstation or Termux).
- `brand-theme status`: show what is applied.
- `brand-theme restore`: put the settings from before the first apply back.
- `brand-theme android [--undo]`: set the phone's system colours to the brand green over adb, dark mode on.

Restart open programs afterwards; Plasma's panel and wallpaper follow at the next login.

## Change
- Colours and fonts: edit `palette.json`, run `python3 build.py`, then `python3 build.py --check` (contrast 4.5:1 for text, 3:1 for shapes, files up to date), then `brand-theme apply`.
- Wallpapers: `python3 wallpaper.py` (needs numpy, scipy and Pillow).
- Everything in `theme/` is generated; do not edit it by hand.

## Licences
Theme files and scripts: MIT. Fonts: SIL Open Font License 1.1, texts in `fonts/`.
