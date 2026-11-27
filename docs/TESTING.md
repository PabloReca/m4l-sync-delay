# Testing

There are two layers of tests.

## 1. Static validation (runs everywhere, including CI)

`python3 tools/validate.py` checks the committed files without Max:

| # | Check |
|---|---|
| 1 | `.maxpat` is valid JSON; the `.amxd` is a real Max Audio Effect container (not a renamed `.maxpat`), its chunk sizes are consistent, it has the same chunk sequence as the factory Max 9 audio effects, and its embedded patcher is identical to the `.maxpat`. |
| 2 | Every object exists in Max 9 (local installation, or the `tools/max9_objects.json` snapshot). |
| 3 | Every patch cord points to an existing object and to a valid outlet/inlet index. |
| 4 | Live API wiring: `live.thisdevice` → `path live_set` → `live.path`; middle outlet → `live.observer tempo`; left outlet → `live.object`; both → `split 20. 999.` |
| 5, 7 | A single control (`live.dial`, enum) with exactly the 25 positions in order; `1/1` appears once. |
| 6 | For each position, `beats × multiplier` equals the specification, in exact fraction arithmetic. |
| 8, 9 | Signal graph: L → delay L → out L and R → R only; no path from input to output that skips the delay line (no dry); no cycles (no feedback); the `gen~` line only ever writes the input. |

## 2. In-Max test suite (macOS, local)

`tests/max/run_max_tests.sh` opens the device in the Max 9 bundled with Live, instruments
it in memory through JS scripting (`tests/max/runner.js`) and renders audio with the
**NonRealTime** driver at 48 kHz. With Overdrive + "Scheduler in Audio Interrupt" the
scheduler runs in audio time, so timed events are sample-deterministic.
`tools/validate.py tests/results/*.json` evaluates the results.

What it measures:

- **D2/D3/D5:** Max instantiates all 67 objects and all 80 patch cords, and the dial parameter
  exposes the 25 positions.
- **D4:** no delay is computed before a valid tempo arrives; tempos 0, −10, 19.99, 1000 and
  5000 are ignored.
- **D6:** 25 positions × 7 tempos (20, 60, 90, 120, 133.33, 174, 999 BPM): delay time,
  dial position and all displays are correct. The largest relative error measured
  against the formula is 2.2e-16.
- **D8:** impulse responses: L impulse (gain 1) and R impulse (gain −0.5). The delay is
  measured as the centroid of the output and must match theory within 0.01 samples,
  with gain preserved and no other non-zero samples. That rules out dry signal,
  repeats (feedback) and crosstalk. Cases include 12 000 ms, 7.8125 ms (1/256 at 120)
  and 0.6256 ms (1/256 triplet at 999).
- **D10:** continuous sines while switching positions (including a fast 1/16T → 1/32T →
  1/32D turn) and changing tempo mid-run. The worst |second difference| of the output
  must stay below 0.003 (a clean 0.5-amplitude sine gives about 0.0004–0.0009).

### Control experiments

The control experiments show that the tests can actually fail:

```bash
python3 src/build.py --xfade-ms 0 --out-dir /tmp/ctl_xfade0     # no crossfade
python3 src/build.py --engine tap --out-dir /tmp/ctl_tap        # tapin~/tapout~
tests/max/run_max_tests.sh /tmp/ctl_xfade0/Sync_Delay.maxpat 64 bpatcher
tests/max/run_max_tests.sh /tmp/ctl_tap/Sync_Delay.maxpat 512 bpatcher
```

| Variant | Result |
|---|---|
| Without the crossfade | D10 fails: second-difference peaks of 0.79 and 0.98 at the switch points, about 400× the shipping device. |
| `tapout~`, vector 512 | D8 fails: 1/128T @ 999 BPM, 1/256 @ 120 BPM and 1/256T @ 999 BPM all measure 513 samples (expected 60.06 / 375 / 30.03). |

## Last recorded run

Max 9.0.8 (bundled with Live 12.2.7), macOS, 48 kHz: `.amxd` opened by Max (vectors 64
and 512) and `.maxpat` in a bpatcher (vector 64). **90 PASS, 0 FAIL.**

## Not covered

- Reading the tempo from a running Live Set (outside Live there is no `live_set`). The
  wiring follows the official `live.path` / `live.observer` / `live.object` reference.
- Loading the device on a track in Live, parameter automation, listening tests, and the
  visual layout.
