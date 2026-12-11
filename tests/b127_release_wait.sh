#!/bin/bash
# B-127: the release check waits for a board whose update this run started (the update runs about a minute in the background on the board)
# Usage: bash tests/b127_release_wait.sh ROOT   -> prints PASS lines, exit 1 on a failure
ROOT="$1"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
release_of() { echo 2.50.5; }; ace_dir() { echo "$W/no-panel"; }; boards_list() { echo u@board; }
wm_ssh() { local c; c=$(cat "$W/n" 2>/dev/null || echo 0); c=$((c + 1)); echo "$c" > "$W/n"; if [ "$c" -ge 3 ]; then echo 2.50.5; else echo 2.50.4; fi; }
sleep() { :; }
eval "$(sed -n '/^release_report() {/,/^}/p' "$ROOT/installer.sh")"
fail=0
BOARDS_STARTED=(u@board); out="$(release_report)"; rc=$?
if [ "$rc" = 0 ] && grep -q 'waiting for board u@board' <<< "$out" && grep -q '2.50.5' <<< "$out" && ! grep -q 'not the Pi release' <<< "$out"; then echo "PASS waits for a board it started and then sees the new release"; else echo "FAIL started board: rc=$rc"; echo "$out"; fail=1; fi
echo 0 > "$W/n"; BOARDS_STARTED=(); out="$(release_report)"; rc=$?
if [ "$rc" = 1 ] && grep -q 'not the Pi release' <<< "$out" && [ "$(cat "$W/n")" = 1 ]; then echo "PASS a board not started by this run is read once and reported behind"; else echo "FAIL not started: rc=$rc n=$(cat "$W/n")"; echo "$out"; fail=1; fi
echo -100 > "$W/n"; BOARDS_STARTED=(u@board); WM_BOARD_WAIT=20; out="$(release_report)"; rc=$?
if [ "$rc" = 1 ] && grep -q 'not the Pi release' <<< "$out"; then echo "PASS a started board that never finishes is still reported after the wait"; else echo "FAIL never finishes: rc=$rc"; fail=1; fi
exit $fail
