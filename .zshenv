# Read by every zsh, also non-interactive ones (`ssh host cmd`, scripts run with zsh). sshd's compiled
# PATH (/usr/bin:/bin:/usr/sbin:/sbin) lacks /usr/local/bin (claude-code-update, update-system) and
# ~/.local/bin (yadm-sync-all, ws-sync, rc); /etc/profile adds them only to login shells.
typeset -U path PATH
path=("$HOME/.local/bin" /usr/local/bin(N/) $path)  # (N/): only if it exists (not in Termux)
# File Accountant cut-over (file-accountant-rs scripts/cutover.sh): `fa` = fa-rs, `fa-py` = Python, ahead of
# ~/.local/bin where uv owns `fa`; the directory exists only where the cut-over ran (rollback renames it).
path=("$HOME/.local/share/file-accountant-rs/bin"(N/) $path)
# pnpm 11+ refuses global commands (`pnpm root -g`, topgrade's pnpm step, `pnpm add -g`) while its global
# bin dir is not in PATH; `pnpm setup` would write this into an rc file. Only where pnpm is installed.
(( $+commands[pnpm] )) && export PNPM_HOME="$HOME/.local/share/pnpm" && path=("$PNPM_HOME/bin" $path)
export PATH
# Termux: Android denies hard links in app storage, so uv copies at once instead of warning
# "Failed to hardlink files" on every tool upgrade.
[[ -n ${TERMUX_VERSION:-} ]] && export UV_LINK_MODE=copy
