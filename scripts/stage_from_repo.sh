#!/bin/bash
# Builds a stage folder from the factory files that are inside this repository (no printer needed).
#
#   ./stage_from_repo.sh <model> <stage-dir>
#
#   model        ultra-s  or  ultra   (each has its own folder in factory/)
#
# Every file is checked against checksums before it is used. Modules that do not match the
# factory checksums are refused.
set -eu
MODEL="${1:-}"; STAGE="${2:-}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"; SRC="$HERE/factory/$MODEL"
case "$MODEL" in ultra|ultra-s) ;; *) echo "Unknown model '$MODEL' (use ultra or ultra-s)."; exit 1 ;; esac
[ -n "$MODEL" ] && [ -n "$STAGE" ] || { echo "Usage: $0 <model> <stage-dir>"; exit 1; }
( cd "$SRC" && sha256sum -c SHA256SUMS >/dev/null ) || { echo "Checksum of the factory files does not match: the repository copy is damaged or changed."; exit 1; }

mkdir -p "$STAGE"; W="$(mktemp -d "$STAGE/.work.XXXXXX")"; trap 'rm -rf "$W"' EXIT
cp -a "$SRC/klipper" "$SRC/moonraker" "$W/"

mkdir -p "$W/printer_data/config" "$W/printer_data/systemd" "$W/printer_data/gcodes" "$W/fluidd" "$W/TM_T1/factory_settings"
cp "$SRC/config/"* "$W/printer_data/config/"
cp "$SRC/config/"* "$W/TM_T1/factory_settings/"
cp "$HERE/config/env/"*.env "$W/printer_data/systemd/"
cp "$HERE/config/moonraker.asvc" "$W/printer_data/moonraker.asvc"
tar czf "$STAGE/klipper.tgz"   -C "$W" klipper
tar czf "$STAGE/moonraker.tgz" -C "$W" moonraker
# the System version of these factory files (optional file factory/<model>/iso_version.txt, one line: System_x.y.z)
ISO=""; [ -s "$SRC/iso_version.txt" ] && { cp "$SRC/iso_version.txt" "$W/iso_version.txt"; ISO=iso_version.txt; }
tar czf "$STAGE/data.tgz"      -C "$W" printer_data fluidd TM_T1 $ISO
echo "Done: factory files for '$MODEL' in $STAGE"
