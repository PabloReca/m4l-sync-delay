# SYNC DELAY: tempo-synced delay for Ableton Live (Max for Live)

[![CI](https://github.com/PabloReca/m4l-sync-delay/actions/workflows/ci.yml/badge.svg)](https://github.com/PabloReca/m4l-sync-delay/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A minimal **Max for Live audio effect** for **Ableton Live**: a stereo delay locked to the
project tempo, **100% wet**, with **no feedback**, controlled by a single dial.

- One dial, **25 discrete positions**: `1/1`, then `1/2 … 1/256`, each as normal,
  dotted (×1.5) and triplet (×2/3). `1/1` has no dotted/triplet variants.
- Follows the Live Set tempo automatically (Live API), including tempo changes.
- Shows the note division, normal/dotted/triplet, the delay time in ms and the BPM.
- Left and right channels are delayed independently. No dry signal, no feedback,
  no saturation, no modulation.
- Clean time changes: every change crossfades between two read heads (20 ms), so there
  are no clicks and no tape-style pitch glide.

## Install

1. Download `Sync_Delay.amxd` from the [latest release](https://github.com/PabloReca/m4l-sync-delay/releases)
   (or from [`device/`](device/)).
2. Drag it onto an **audio track** in Ableton Live.

Requires Ableton Live with Max for Live (Live Suite, or Standard with the Max for Live
add-on). Built and tested with Max 9.0.8 as bundled with Live 12.2.7; older versions
have not been tested.

## How it works

```
LIVE API   live.thisdevice -> "path live_set" -> live.path
             live.path (middle outlet, follows the path) -> live.observer tempo --+
             live.path (left outlet) -> live.object <- "get tempo" (on load)     |
                                                                                 +-> [split 20. 999.]
MATH       live.dial (enum 0..24) -> coll (N D label type)
             delay_ms = 60000 * N / (D * BPM)      N/D = quarter notes x multiplier (exact)
ENGINE     change -> speedlim 40 -> new time goes to the INACTIVE read head
             -> 20 ms crossfade (line~)
AUDIO      plugin~ L -> gen~ (13 s delay line, 2 heads, cubic interp.) -> A(1-x)+Bx -> master -> plugout~ L
           plugin~ R -> gen~ (same, independent)                                         -> plugout~ R
```

- **Formula:** `quarter_note_ms = 60000 / BPM`, `delay_ms = quarter_note_ms × beats × multiplier`.
  Each position stores `beats × multiplier` as an exact fraction; Max 9 message floats
  are 64-bit, so nothing is rounded before the audio engine.
- **Range:** Live's tempo goes from 20 to 999 BPM, so delays range from 0.6256 ms
  (1/256 triplet at 999 BPM) to 12 000 ms (1/1 at 20 BPM). The buffer holds 13 s.
- **Start-up:** the output stays muted until a valid tempo has arrived and the first
  delay time is set, so the device never passes undelayed audio while initialising.

### Why `gen~` instead of `tapin~` / `tapout~`

`tapout~` cannot delay by less than one signal vector. Measured in Max with a 512-sample
vector, 1/128 triplet at 999 BPM came out at 513 samples instead of 60.06, and even
1/256 at 120 BPM came out at 513 instead of 375. `gen~` runs per sample and has no such
limit. The comparison is reproducible with the control experiments in
[docs/TESTING.md](docs/TESTING.md).

## Project layout

| Path | What it is |
|---|---|
| `device/Sync_Delay.amxd` | The device: Max Audio Effect container (`ampf`/`aaaa`, `meta`, `ptch`/`mx@c`), the same layout Max 9 writes. Generated, but committed so it can be downloaded directly. |
| `device/Sync_Delay.maxpat` | The same patcher as an editable Max patch. |
| `src/build.py` | Generates both files. **This is the source of truth.** The build is deterministic. |
| `tools/validate.py` | Static validation, plus evaluation of results measured inside Max. |
| `tools/max9_objects.json` | Object names known to Max 9.0.8, so validation runs without Max (CI). |
| `tests/max/` | Test suite that runs inside Max 9 (macOS) with the NonRealTime audio driver. |

## Development

```bash
python3 src/build.py          # regenerate device/
python3 tools/validate.py     # static validation (also runs in CI)
```

Edit `src/build.py`, rebuild, and commit `device/` together with the source; CI fails
if `device/` does not match a fresh build.

To run the audio test suite inside Max (macOS, Max 9 from Live, no other Max running):

```bash
tests/max/run_max_tests.sh device/Sync_Delay.amxd 64 open
tests/max/run_max_tests.sh device/Sync_Delay.amxd 512 open
tests/max/run_max_tests.sh device/Sync_Delay.maxpat 64 bpatcher
python3 tools/validate.py tests/results/*.json
```

The script backs up and restores Max's preference files (it switches the audio driver
to NonRealTime, so no audio hardware is used) and brings Max to the front for about a
minute per run. See [docs/TESTING.md](docs/TESTING.md) for what is verified.

## Status

Verified inside Max 9.0.8: object instantiation, all 175 position × tempo combinations,
real audio delay accuracy, stereo independence, no dry/feedback, click-free switching.
**Not yet verified inside a running Ableton Live** (tempo via the Live API, loading on a
track, automation, listening). Reports from Live users are very welcome.

## License

[MIT](LICENSE)
