# Read by every zsh, also non-interactive ones (`ssh host cmd`, scripts run with zsh). sshd's compiled
# PATH (/usr/bin:/bin:/usr/sbin:/sbin) lacks /usr/local/bin (claude-code-update, update-system) and
# ~/.local/bin (yadm-sync-all, ws-sync, rc); /etc/profile adds them only to login shells.
typeset -U path PATH
path=("$HOME/.local/bin" /usr/local/bin(N/) $path)  # (N/): only if it exists (not in Termux)
# pnpm 11+ refuses global commands (`pnpm root -g`, topgrade's pnpm step, `pnpm add -g`) while its global
# bin dir is not in PATH; `pnpm setup` would write this into an rc file. Only where pnpm is installed.
(( $+commands[pnpm] )) && export PNPM_HOME="$HOME/.local/share/pnpm" && path=("$PNPM_HOME/bin" $path)
export PATH
# Termux: Android denies hard links in app storage, so uv copies at once instead of warning
# "Failed to hardlink files" on every tool upgrade.
[[ -n ${TERMUX_VERSION:-} ]] && export UV_LINK_MODE=copy
