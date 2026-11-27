# Changelog

## 1.0.0 (unreleased)

First public version.

- Stereo delay synced to the Live Set tempo, 100% wet, no feedback.
- Single 25-position dial: 1/1, then 1/2 … 1/256 each as normal, dotted and triplet.
- Displays: note division, normal/dotted/triplet, delay time in ms, project BPM, "100% WET".
- Per-sample `gen~` delay line (13 s) with two read heads and a 20 ms crossfade on
  every time change: no clicks, no pitch glide.
- Reproducible build (`src/build.py`), static validation (`tools/validate.py`) and an
  in-Max audio test suite (`tests/max/`).
