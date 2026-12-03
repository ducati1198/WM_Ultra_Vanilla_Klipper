#!/bin/bash
# The screen boards update only when SCREEN_VERSION changes. This stamp ties the screen files to that number:
# SCREEN_FILES.sha256 holds "<sha256 of the screen files>  <SCREEN_VERSION>". The test suite fails when the files changed and the stamp
# (so the version) did not (2.47.1: the red/green lines of 2.46.0 never reached a screen board because the version stayed S1.5.3).
#   bash scripts/screen_stamp.sh            print the stamp of the files now
#   bash scripts/screen_stamp.sh --write    write SCREEN_FILES.sha256 (refuses when the files changed but SCREEN_VERSION is still the stamped one)
#   bash scripts/screen_stamp.sh --check    exit 1 when the stamp does not match the files and SCREEN_VERSION
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
H="$( { printf '%s\n' scripts/screen_board.sh scripts/lib_free_space.sh scripts/screen_board_inspect.sh scripts/screen_board_precheck.sh config/pins/addons.txt SCREEN_NEEDS_PI
        find zr_tools screen_rescue usb_flags -type f ! -name '*.pyc' ! -path '*__pycache__*'; } | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -d' ' -f1)"
V="$(head -n1 SCREEN_VERSION | tr -d '[:space:]')"
NOW="$H  $V"; OLD="$(head -n1 SCREEN_FILES.sha256 2>/dev/null || true)"
case "${1:-}" in
    --write) if [ -n "$OLD" ] && [ "${OLD%% *}" != "$H" ] && [ "${OLD##* }" = "$V" ]; then
                 echo "the screen files changed but SCREEN_VERSION is still $V: bump SCREEN_VERSION (and say why in CHANGELOG.md) first, then run this again"; exit 1; fi
             echo "$NOW" > SCREEN_FILES.sha256; echo "wrote SCREEN_FILES.sha256 ($V)" ;;
    --check) if [ "$OLD" = "$NOW" ]; then echo "screen stamp ok ($V)"; exit 0; fi
             if [ "${OLD%% *}" != "$H" ] && [ "${OLD##* }" = "$V" ]; then echo "screen files changed, SCREEN_VERSION still $V: bump it, then bash scripts/screen_stamp.sh --write"
             else echo "SCREEN_FILES.sha256 is out of date: bash scripts/screen_stamp.sh --write"; fi; exit 1 ;;
    *) echo "$NOW" ;;
esac
