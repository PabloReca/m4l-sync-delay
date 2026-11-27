#!/bin/bash
# Run the test suite inside the Max 9 that ships with Ableton Live (macOS only).
#
# usage: tests/max/run_max_tests.sh <device/Sync_Delay.amxd|.maxpat> [sigvs=64] [open|bpatcher]
#   open      (for .amxd) Max opens the device as a document, like File > Open
#   bpatcher  (for .maxpat) the device is loaded inside a bpatcher
#
# Side effects, all reverted on exit:
#   * Max's top-level preference files are backed up and restored (the suite switches the
#     audio driver to NonRealTime, so no audio hardware is touched).
#   * Max crash-recovery entries created by this run are removed.
# Max is brought to the front while the device is open (open mode).
# Env: MAX_APP (path to Max.app), SD_TIMEOUT (seconds, default 240).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SRC_DEV="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
VS="${2:-64}"
MODE="${3:-open}"
MAX_APP="${MAX_APP:-/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/Max/Max.app}"
SETTINGS="$HOME/Library/Application Support/Cycling '74/Max 9/Settings"
CR="$HOME/Library/Application Support/Cycling '74/Max 9/Crash Recovery"
TAG="$(basename "$SRC_DEV" | tr '.' '_')_vs${VS}_$MODE"
OUT_DIR="$ROOT/tests/results"

[ -d "$MAX_APP" ] || { echo "ERROR: Max not found at $MAX_APP (set MAX_APP)"; exit 2; }
if pgrep -f "Max.app/Contents/MacOS/Max" >/dev/null; then
  echo "ERROR: a Max process is already running (maybe Live's). Close it first."; exit 2
fi

# Work in a temp folder without spaces: paths become [js] arguments.
WORK="$(mktemp -d /tmp/m4l-sync-delay-test.XXXXXX)"
BK="$WORK/settings_backup"
mkdir -p "$BK" "$OUT_DIR"
cp "$SRC_DEV" "$WORK/" && cp "$HERE/runner.js" "$WORK/"
DEV="$WORK/$(basename "$SRC_DEV")"
RES="$WORK/results_$TAG.json"
PATCH="$WORK/test_$TAG.maxpat"

find "$SETTINGS" -maxdepth 1 -type f -exec cp -p {} "$BK/" \;
ls -1 "$SETTINGS" > "$WORK/settings_before.txt"

cleanup() {
  PID="$(pgrep -f "Max.app/Contents/MacOS/Max")"
  [ -n "$PID" ] && { echo "(Max did not quit by itself; killing it)"; kill $PID; sleep 2; }
  grep -l "m4l-sync-delay-test" "$CR"/maxworkspace-*.txt 2>/dev/null | while read -r f; do rm -f "$f"; done
  cp -p "$BK"/* "$SETTINGS"/
  ls -1 "$SETTINGS" | while read -r f; do
    grep -qxF "$f" "$WORK/settings_before.txt" || { [ -f "$SETTINGS/$f" ] && rm -f "$SETTINGS/$f"; }
  done
  [ -s "$RES" ] && cp "$RES" "$OUT_DIR/"
  [ -f "$RES.log" ] && cp "$RES.log" "$OUT_DIR/"
  rm -rf "$WORK"
}
trap cleanup EXIT

python3 "$HERE/make_test_patch.py" "$DEV" "$PATCH" "$RES" "$VS" "$MODE"
if [ "$MODE" = "open" ]; then
  open -a "$MAX_APP" "$DEV"; sleep 8; open -a "$MAX_APP" "$PATCH"
  # max.frontpatcher is only set while Max is the active app: keep re-activating Max
  # until the runner has found the device (or give up after ~40 s).
  for _ in $(seq 1 20); do
    grep -q "frontpatcher=Sync_Delay" "$RES.log" 2>/dev/null && break
    open -a "$MAX_APP"; sleep 2
  done
else
  open -g -a "$MAX_APP" "$PATCH"
fi
for _ in $(seq 1 "${SD_TIMEOUT:-240}"); do [ -s "$RES" ] && break; sleep 1; done
# the runner sends "max quit" when done; give it a moment
for _ in $(seq 1 20); do pgrep -f "Max.app/Contents/MacOS/Max" >/dev/null || break; sleep 0.5; done
if [ -s "$RES" ]; then echo "RESULTS $OUT_DIR/results_$TAG.json"; else echo "NO RESULTS (timeout)"; exit 1; fi
