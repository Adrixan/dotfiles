#!/usr/bin/env bash
# Tests for rc reply / reply-read / reply-get interim and final handling (local role path).
set -u
export XDG_STATE_HOME; XDG_STATE_HOME="$(mktemp -d -p "${RC_TEST_TMP:-$PWD}" rcstate.XXXX)"
RC="$HOME/.local/bin/rc"; R=zz-test-role; pass=0; fail=0
t() { local name="$1" want="$2"; shift 2; local got; got="$("$@" 2>/dev/null; echo "rc=$?")"; got="${got##*rc=}"
  if [[ "$got" == "$want" ]]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $name: exit $got, want $want"; fi; }
out() { "$RC" reply-get "$R" "$@" 2>/dev/null; }
t "none yet" 3 "$RC" reply-get $R id1
"$RC" reply id1 --interim "working on it" >/dev/null
t "interim -> 4" 4 "$RC" reply-get $R id1
t "after interim pickup, none" 3 "$RC" reply-get $R id1
"$RC" reply id1 "the result" >/dev/null
[[ "$(out id1)" == "the result" ]] && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL final text"; }
t "after final, none" 3 "$RC" reply-get $R id1
msg="$("$RC" reply id1 "late addition")"; [[ "$msg" == *"already picked up a final"* ]] && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL late warning: $msg"; }
t "late reply still readable" 0 "$RC" reply-get $R id1
"$RC" reply id2 --interim "step 1" >/dev/null; "$RC" reply id2 - <<<"final from stdin" >/dev/null
o="$(out id2)"; [[ "$o" == *"step 1"* && "$o" == *"final from stdin"* ]] && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL merged: $o"; }
"$RC" reply id3 --interim "s1" >/dev/null
( sleep 6; "$RC" reply id3 "done3" >/dev/null ) &
o="$("$RC" reply-get $R id3 --wait 30s --final 2>/dev/null)"; st=$?
[[ $st -eq 0 && "$o" == *s1* && "$o" == *done3* ]] && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL --final: $st $o"; }
wait
t "bad wait" 2 "$RC" reply-get $R id4 --wait 5x
t "wait units 2s" 3 "$RC" reply-get $R id4 --wait 2s
t "bare minutes 0" 3 "$RC" reply-get $R id4 --wait 0
"$RC" reply id5 --interim "only interim" >/dev/null
t "--final timeout after interim" 4 "$RC" reply-get $R id5 --wait 2s --final
rm -rf "$XDG_STATE_HOME"
echo "pass=$pass fail=$fail"; [[ $fail -eq 0 ]]
