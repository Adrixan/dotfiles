#!/usr/bin/env bash
# Offline tests for rc send-local stream-json verification, error reporting, logging, and stdin isolation.
set -euo pipefail

RC="${RC_BIN:-$HOME/.local/bin/rc}"
TMP="$(mktemp -d -p "${RC_TEST_TMP:-/tmp}" rc-send-test.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT

TEST_HOME="$TMP/home"
FAKE_BIN="$TMP/bin"
LOG_FILE="$TMP/logger.log"
ARGV_FILE="$TMP/claude.argv"
STDIN_FILE="$TMP/claude.stdin"
mkdir -p "$TEST_HOME/.config/claude-rc" "$TEST_HOME/.local/state" "$FAKE_BIN"

cat > "$TEST_HOME/.config/claude-rc/educator.conf" <<'EOF'
RC_DIR=/tmp/fake/Prof. Aufner
RC_NAME=educator
RC_ARGS=
EOF

cat > "$FAKE_BIN/systemctl" <<'EOF'
#!/usr/bin/env bash
if [[ "${1:-}" == "--user" && "${2:-}" == "is-active" ]]; then
    exit 0
fi
exit 0
EOF

cat > "$FAKE_BIN/logger" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$RC_TEST_LOG"
EOF

cat > "$FAKE_BIN/claude" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$@" > "$RC_TEST_ARGV"
cat > "$RC_TEST_STDIN"
case "${TEST_CASE:-}" in
    ok_array_no_prose)
        printf '%s\n' \
            '{"type":"system","subtype":"init"}' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_1","name":"SendMessage","input":{"to":"educator","message":"hello"}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_1","content":[{"type":"text","text":"{\"success\":true,\"message\":\"queued\"}"}]}]}}' \
            '{"type":"assistant","message":{"content":[{"type":"text","text":"Message handed off."}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"Message handed off."}'
        exit 0 ;;
    ok_string_folder_ref)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_2","name":"SendMessage","input":{"to":"prof-aufner-e3 [a1b2c3]","message":"hello"}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_2","content":"{\"success\":true,\"message\":\"queued\"}"}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"SENT prof-aufner-e3"}'
        exit 0 ;;
    fail_unconfirmed)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_3","name":"SendMessage","input":{"to":"educator","message":"hello"}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_3","content":[{"type":"text","text":"{\"success\":false,\"message\":\"Failed to send to educator.\",\"delivery\":\"unconfirmed\"}"}]}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"FAILED Failed to send to educator. (delivery unconfirmed)"}'
        exit 0 ;;
    fail_auth_synthetic)
        printf '%s\n' \
            '{"type":"assistant","message":{"model":"<synthetic>","content":[{"type":"text","text":"Failed to authenticate: this login reached its time limit and cannot be renewed."}]}}' \
            '{"type":"result","subtype":"success","is_error":true,"result":"Failed to authenticate: this login reached its time limit and cannot be renewed."}'
        exit 1 ;;
    fail_no_unique_target)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_4","name":"ListAgents","input":{}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_4","content":"Peer sessions (0)"}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"FAILED no unique target (none)"}'
        exit 0 ;;
    fail_spoofed_sent)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"text","text":"SENT educator"}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"SENT educator"}'
        exit 0 ;;
    fail_wrong_target)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_5","name":"SendMessage","input":{"to":"other-role","message":"hello"}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_5","content":"{\"success\":true,\"message\":\"queued\"}"}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"SENT other-role"}'
        exit 0 ;;
    fail_nonjson_tool_err)
        printf '%s\n' \
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_6","name":"SendMessage","input":{"to":"educator","message":"hello"}}]}}' \
            '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_6","is_error":true,"content":"permission denied by policy"}]}}' \
            '{"type":"result","subtype":"success","is_error":false,"result":"FAILED permission denied"}'
        exit 0 ;;
    fail_timeout)
        printf '%s\n' '{"type":"assistant","message":{"content":[{"type":"text","text":"still working"}]}}'
        exit 124 ;;
    fail_crash_nonjson)
        printf '%s\n' 'claude: binary crashed unexpectedly' >&2
        exit 127 ;;
    fail_empty)
        exit 1 ;;
    *)
        printf '%s\n' "unknown TEST_CASE=${TEST_CASE:-}" >&2
        exit 99 ;;
esac
EOF

chmod 700 "$FAKE_BIN/systemctl" "$FAKE_BIN/logger" "$FAKE_BIN/claude"

pass=0
fail=0
out_file="$TMP/stdout"
err_file="$TMP/stderr"

run_case() {
    local case_name="$1" want_rc="$2" want_out="$3" want_err="$4" want_log="$5" payload="${6:-hello}"
    : > "$LOG_FILE"
    : > "$ARGV_FILE"
    : > "$STDIN_FILE"
    local got_rc=0
    printf '%s' "$payload" | env HOME="$TEST_HOME" XDG_STATE_HOME="$TEST_HOME/.local/state" \
        PATH="$FAKE_BIN:$PATH" TEST_CASE="$case_name" RC_TEST_LOG="$LOG_FILE" \
        RC_TEST_ARGV="$ARGV_FILE" RC_TEST_STDIN="$STDIN_FILE" \
        "$RC" send-local educator --from "test-sender" >"$out_file" 2>"$err_file" || got_rc=$?
    local got_out got_err got_log
    got_out="$(cat "$out_file")"
    got_err="$(cat "$err_file")"
    got_log="$(cat "$LOG_FILE")"
    local ok=1
    [[ "$got_rc" -eq "$want_rc" ]] || { echo "FAIL $case_name: rc=$got_rc want=$want_rc"; ok=0; }
    if [[ -z "$want_out" ]]; then
        [[ -z "$got_out" ]] || { echo "FAIL $case_name: expected empty stdout, got: $got_out"; ok=0; }
    else
        [[ "$got_out" == *"$want_out"* ]] || { echo "FAIL $case_name: stdout='$got_out' missing '$want_out'"; ok=0; }
    fi
    if [[ -n "$want_err" ]]; then
        [[ "$got_err" == *"$want_err"* ]] || { echo "FAIL $case_name: stderr='$got_err' missing '$want_err'"; ok=0; }
    fi
    [[ "$got_log" == *"$want_log"* ]] || { echo "FAIL $case_name: log='$got_log' missing '$want_log'"; ok=0; }
    if [[ "$ok" -eq 1 ]]; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1))
    fi
}

run_case ok_array_no_prose 0 "delivered" "" "result=SENT educator"
run_case ok_string_folder_ref 0 "delivered" "" "result=SENT prof-aufner-e3 [a1b2c3]"
run_case fail_unconfirmed 1 "" "Failed to send to educator. (delivery unconfirmed)" "result=FAILED Failed to send to educator. (delivery unconfirmed)"
run_case fail_auth_synthetic 1 "" "Failed to authenticate" "result=FAILED Failed to authenticate"
run_case fail_no_unique_target 1 "" "no unique target (none)" "result=FAILED no unique target (none)"
run_case fail_spoofed_sent 1 "" "relay did not call SendMessage" "result=FAILED relay did not call SendMessage"
run_case fail_wrong_target 1 "" "unexpected SendMessage target: other-role" "result=FAILED unexpected SendMessage target: other-role"
run_case fail_nonjson_tool_err 1 "" "permission denied by policy" "result=FAILED permission denied by policy"
run_case fail_timeout 1 "" "timeout after" "result=FAILED timeout after"
run_case fail_crash_nonjson 1 "" "relay exited 127" "result=FAILED relay exited 127"
run_case fail_empty 1 "" "no output" "result=FAILED relay produced no output"

# Case 12: stdin isolation and required stream-json flags passed to claude
run_case ok_array_no_prose 0 "delivered" "" "result=SENT educator" $'line1\nextra-stdin-line'
stdin_bytes="$(wc -c < "$STDIN_FILE")"
argv_text="$(cat "$ARGV_FILE")"
c12_ok=1
[[ "$stdin_bytes" -eq 0 ]] || { echo "FAIL stdin_and_flags: claude received $stdin_bytes stdin bytes"; c12_ok=0; }
[[ "$argv_text" == *$'--output-format\nstream-json\n--verbose'* ]] || { echo "FAIL stdin_and_flags: missing --output-format stream-json --verbose in argv"; c12_ok=0; }
if [[ "$c12_ok" -eq 1 ]]; then
    pass=$((pass + 1))
else
    fail=$((fail + 1))
fi

# Drop the extra pass counted by run_case inside case 12 so the count reflects 12 distinct cases.
pass=$((pass - 1))

echo "pass=$pass fail=$fail"
[[ "$fail" -eq 0 ]]
