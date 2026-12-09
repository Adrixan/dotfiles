#!/bin/bash
# Sandbox checks for rc's automatic stop (--ttl; Peter, 2026-12-09: no automatic stop unless asked). No real units:
# systemctl and systemd-run are fakes that log their arguments.
# Usage: ~/.local/share/rc/test_ttl.sh <absolute scratch dir> (deleted and recreated)
set -u
SB="${1:?absolute sandbox dir}"; RC="$HOME/.local/bin/rc"; pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass+1)); echo "ok   $1"; else fail=$((fail+1)); echo "FAIL $1"; fi; }
rm -rf "$SB"; mkdir -p "$SB/bin"
cat > "$SB/bin/systemctl" <<'F'
#!/bin/bash
echo "systemctl $*" >> "$SB_LOG"
[[ "$*" == *"is-active"*"rc-ttl-"* && -e "$SB_TIMER" ]] && exit 0
[[ "$*" == *"is-active"* ]] && exit 3
exit 0
F
cat > "$SB/bin/systemd-run" <<'F'
#!/bin/bash
echo "systemd-run $*" >> "$SB_LOG"
F
chmod +x "$SB/bin/"*
funcs="$(sed -n -e '/^ttl_value() {/,/^}/p' -e '/^set_ttl() {/,/^}/p' -e '/^job_origin() {/,/^}/p' "$RC")"
# t <env assignments...> -- <shell code>: runs the extracted functions with the fakes, prints stdout
t() {
    local -a e=(); while [[ "$1" != -- ]]; do e+=("$1"); shift; done; shift
    env -i HOME="$SB" PATH="$SB/bin:/usr/bin:/bin" SB_LOG="$SB/log" SB_TIMER="$SB/timer" RC_BIN=/x/rc \
        STOP_WAIT_MIN=10 STOP_HARD_FACTOR=2 "${e[@]}" bash -c "$funcs"$'\n'"$1"
}
ok "none, off and 0 mean no auto-stop" '[[ "$(t -- "ttl_value none; ttl_value OFF; ttl_value 0")" == $'"'"'none\nnone\nnone'"'"' ]]'
ok "durations pass" '[[ "$(t -- "ttl_value 4h; ttl_value 90m; ttl_value 1h30m; ttl_value 2d")" == $'"'"'4h\n90m\n1h30m\n2d'"'"' ]]'
ok "garbage refused" '! t -- "ttl_value 4x" >/dev/null && ! t -- "ttl_value \"\"" >/dev/null && ! t -- "ttl_value \"4h; rm\"" >/dev/null'
: > "$SB/log"; out="$(t -- "set_ttl code-x 4h")"
ok "explicit ttl starts a timer that asks for the handoff (no --now)" '[[ "$(grep systemd-run "$SB/log")" == *"--unit rc-ttl-code-x --on-active=4h"*"/x/rc down code-x" && "$(grep systemd-run "$SB/log")" != *--now* ]]'
ok "explicit ttl says handoff first, forced after 20 min" '[[ "$out" == *"after its handoff, at the latest 20 min later"* ]]'
ok "an old timer is replaced" '[[ "$(head -2 "$SB/log")" == *"stop rc-ttl-code-x.timer"* ]]'
: > "$SB/log"; out="$(t INVOCATION_ID=abc -- "set_ttl code-x 3h")"
ok "scheduled job (service, no RC_DIR) keeps the hard stop" '[[ "$(grep systemd-run "$SB/log")" == *"/x/rc down code-x --now" && "$out" == *"hard stop"* ]]'
: > "$SB/log"; t INVOCATION_ID=abc RC_DIR=/r -- "set_ttl code-x 3h" >/dev/null
ok "a role session (Greeter) is not a job" '[[ "$(grep systemd-run "$SB/log")" != *--now* ]]'
: > "$SB/log"; t RC_BRIEF_ORIGIN=job -- "set_ttl code-x 3h" >/dev/null
ok "RC_BRIEF_ORIGIN=job keeps the hard stop" '[[ "$(grep systemd-run "$SB/log")" == *--now ]]'
: > "$SB/log"; touch "$SB/timer"; out="$(t -- "set_ttl code-x none")"
ok "none cancels a running timer and starts none" '[[ "$out" == *"auto-stop cancelled"* && "$(cat "$SB/log")" == *"stop rc-ttl-code-x.timer"* && -z "$(grep systemd-run "$SB/log")" ]]'
rm -f "$SB/timer"; : > "$SB/log"; out="$(t -- "set_ttl code-x none")"
ok "none without a timer is quiet" '[[ -z "$out" && -z "$(grep systemd-run "$SB/log")" ]]'
# defaults and wiring in the script itself
ok "RESEARCH_TTL defaults to none" 'grep -qE "^RESEARCH_TTL=none\b" "$RC"'
ok "rc research adds no ttl when the default is none" 'grep -qF "[[ \"\$ttl\" == yes || \"\$RESEARCH_TTL\" == none ]] || args+=(--ttl \"\$RESEARCH_TTL\")" "$RC"'
ok "no timer anywhere runs rc down --now except set_ttl for jobs" '[[ "$(grep -c "down \"\$role\" --now" "$RC")" == 1 ]]'
ok "rc up parses --ttl through ttl_value" 'grep -qF -- "--ttl) ttl=\"\$(ttl_value" "$RC"'
ok "rc up --ttl none cancels on a running role" 'grep -qF "[[ \"\$ttl\" == none ]] && set_ttl \"\$role\" none" "$RC"'
# rc up rejects a bad --ttl before touching units
mkdir -p "$SB/.config/claude-rc"; printf 'RC_DIR="%s"\nRC_NAME="Code: x"\n' "$SB" > "$SB/.config/claude-rc/code-x.conf"
out="$(env -i HOME="$SB" PATH="$SB/bin:/usr/bin:/bin" SB_LOG="$SB/log" SB_TIMER="$SB/timer" bash "$RC" up code-x --ttl 4x 2>&1)"
ok "rc up --ttl 4x is refused" '[[ "$out" == *"--ttl needs a duration"* ]]'
# Greeter slash grammar: "for none" and "for off" become --ttl none, bare words stay project names
sl="$(sed -n '/^slash_start() {/,/^}/p' "$RC")"
ok "slash grammar accepts for none|off|0" 'grep -qF "^([0-9]{1,3}(m|min|h|d)|none|off|0)\$" <<< "$sl"'
ok "slash help mentions no auto-stop" 'grep -qF "no auto-stop unless" "$RC"'
echo "passed $pass, failed $fail"; [[ $fail -eq 0 ]]
