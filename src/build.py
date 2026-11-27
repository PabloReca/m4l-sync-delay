#!/usr/bin/env python3
"""
SYNC DELAY: generator for the Max for Live device.

Writes:
  device/Sync_Delay.maxpat  editable source (Max patcher JSON)
  device/Sync_Delay.amxd    Max Audio Effect device. Binary container
                            ampf/aaaa + meta + ptch(mx@c), the same layout Max 9
                            writes when it saves an (unfrozen) device.

The build is deterministic: running it twice produces byte-identical files.

Patch architecture
------------------
LIVE API   live.thisdevice -> [t b b b] -> "path live_set" -> live.path
           live.path (middle outlet, follows the path) -> live.observer tempo
           live.path (left outlet)                      -> live.object ("get tempo")
           both -> [split 20. 999.]  (Live's tempo range; rejects 0 / invalid values)

MATH       live.dial (enum, 25 positions, integer index)
           -> embedded coll: index -> N D label type
              delay_ms = 60000 * N / (D * BPM)   (N/D = quarter notes * multiplier, exact)
              (Max 9 message floats are 64-bit doubles; nothing is rounded)

AUDIO      plugin~ L -> gen~ (13 s delay line, two read heads A/B) -> plugout~ L
           plugin~ R -> gen~ (same, independent)                    -> plugout~ R
           On a time change the new time is written to the *inactive* head and a
           20 ms crossfade (line~) moves to it: no clicks, no pitch glide.
           Output = (A*(1-x) + B*x) * master. No dry path, no feedback.
"""
import argparse
import json
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEVICE_DIR = os.path.join(ROOT, "device")

# Fixed timestamp stored in the .amxd directory entry (seconds since 1904-01-01,
# the classic Mac epoch) so builds are reproducible. 2026-01-01T00:00:00Z.
MDAT_MAC_EPOCH = 1767225600 + 2082844800


# ---------------------------------------------------------------------------
# Musical table: 25 positions. (label, type, N, D) with quarter_notes * mult = N/D
# ---------------------------------------------------------------------------
def division_table():
    rows = [("1/1", "NORMAL", 4, 1)]  # whole note: no dotted / triplet variants
    for k, den in enumerate([2, 4, 8, 16, 32, 64, 128, 256]):
        p = 2 ** k  # quarter notes of 1/den = 4/den = 2 / 2^k
        rows.append((f"1/{den}", "NORMAL", 2, p))       # x1
        rows.append((f"1/{den}", "DOTTED", 3, p))       # x1.5
        rows.append((f"1/{den}", "TRIPLET", 4, 3 * p))  # x2/3
    return rows


DIVS = division_table()
ENUM_LABELS = [lbl if typ == "NORMAL" else f"{lbl} {typ.capitalize()}"
               for (lbl, typ, _, _) in DIVS]  # "1/8", "1/8 Dotted", "1/8 Triplet"
DEFAULT_INDEX = 4     # 1/4
MAX_DELAY_MS = 13000  # buffer: 1/1 at 20 BPM (Live's minimum tempo) = 12000 ms
SPEEDLIM_MS = 40      # > crossfade time: each crossfade finishes before the next one
UNMUTE_DELAY_MS = 60  # output stays muted until the active head has a valid time

# gen~ cubic interpolation. Measured in Max 9.0.8 (tests/max): with interp="cubic"
# the read index is one sample early compared to "linear"; "+ 1" compensates, and the
# measured delay (impulse centroid) matches the theoretical value to 1e-4 samples.
GEN_INTERP = "cubic"
GEN_OFFSET = " + 1"

# UI palette
W, H = 330.0, 169.0
BG = [0.11, 0.115, 0.125, 1.0]
SCREEN = [0.04, 0.05, 0.06, 1.0]
AMBER = [1.0, 0.66, 0.16, 1.0]
CYAN = [0.45, 0.86, 1.0, 1.0]
GREY = [0.62, 0.64, 0.67, 1.0]


class Patch:
    """Minimal helper to emit Max patcher boxes and patch cords."""

    def __init__(self):
        self.boxes, self.lines, self._n = [], [], 0

    def nid(self):
        self._n += 1
        return f"obj-{self._n}"

    def obj(self, text, ins, outs, outtypes, rect, **extra):
        i = self.nid()
        b = {"id": i, "maxclass": "newobj", "text": text, "numinlets": ins,
             "numoutlets": outs, "outlettype": outtypes, "patching_rect": rect}
        b.update(extra)
        self.boxes.append({"box": b})
        return i

    def msg(self, text, rect):
        i = self.nid()
        self.boxes.append({"box": {"id": i, "maxclass": "message", "text": text,
                                   "numinlets": 2, "numoutlets": 1, "outlettype": [""],
                                   "patching_rect": rect}})
        return i

    def comment(self, text, rect, prect=None, **extra):
        i = self.nid()
        b = {"id": i, "maxclass": "comment", "text": text, "numinlets": 1,
             "numoutlets": 0, "patching_rect": rect}
        if prect:
            b["presentation"] = 1
            b["presentation_rect"] = prect
        b.update(extra)
        self.boxes.append({"box": b})
        return i

    def raw(self, box):
        i = self.nid()
        box["id"] = i
        self.boxes.append({"box": box})
        return i

    def wire(self, src, outlet, dst, inlet):
        self.lines.append({"patchline": {"source": [src, outlet], "destination": [dst, inlet]}})


def gen_delay(p, rect):
    """gen~ with a codebox: per-sample delay line (no one-vector minimum), cubic interp."""
    code = (
        "// SYNC DELAY: delay line with two read heads (A/B). No feedback, no dry.\r\n"
        "// in1 = audio, in2 = time A (ms), in3 = time B (ms)\r\n"
        f"Delay dl(samplerate * {MAX_DELAY_MS // 1000});\r\n"
        "// read BEFORE write: read(n) returns the sample written n samples ago\r\n"
        f"out1 = dl.read(mstosamps(in2){GEN_OFFSET}, interp=\"{GEN_INTERP}\");\r\n"
        f"out2 = dl.read(mstosamps(in3){GEN_OFFSET}, interp=\"{GEN_INTERP}\");\r\n"
        "dl.write(in1);\r\n")
    gb, gl = [], []

    def g(i, text, ins, outs, r):
        gb.append({"box": {"id": i, "maxclass": "newobj", "text": text, "numinlets": ins,
                           "numoutlets": outs, "outlettype": [""] * outs, "patching_rect": r}})
    g("obj-1", "in 1", 0, 1, [20.0, 20.0, 30.0, 22.0])
    g("obj-2", "in 2", 0, 1, [120.0, 20.0, 30.0, 22.0])
    g("obj-3", "in 3", 0, 1, [220.0, 20.0, 30.0, 22.0])
    gb.append({"box": {"id": "obj-4", "maxclass": "codebox", "code": code,
                       "fontface": 0, "fontname": "Menlo", "fontsize": 12.0,
                       "numinlets": 3, "numoutlets": 2, "outlettype": ["", ""],
                       "patching_rect": [20.0, 60.0, 460.0, 150.0]}})
    g("obj-5", "out 1", 1, 0, [20.0, 230.0, 40.0, 22.0])
    g("obj-6", "out 2", 1, 0, [220.0, 230.0, 40.0, 22.0])
    for a, o, b, k in (("obj-1", 0, "obj-4", 0), ("obj-2", 0, "obj-4", 1),
                       ("obj-3", 0, "obj-4", 2), ("obj-4", 0, "obj-5", 0),
                       ("obj-4", 1, "obj-6", 0)):
        gl.append({"patchline": {"source": [a, o], "destination": [b, k]}})
    sub = {"fileversion": 1,
           "appversion": {"major": 9, "minor": 0, "revision": 8, "architecture": "x64",
                          "modernui": 1},
           "classnamespace": "dsp.gen", "rect": [100.0, 100.0, 520.0, 300.0],
           "bglocked": 0, "openinpresentation": 0, "default_fontsize": 12.0,
           "default_fontface": 0, "default_fontname": "Arial", "gridonopen": 1,
           "gridsize": [15.0, 15.0], "gridsnaponopen": 1, "objectsnaponopen": 1,
           "statusbarvisible": 2, "toolbarvisible": 1, "boxes": gb, "lines": gl}
    return p.obj("gen~", 3, 2, ["signal", "signal"], rect, patcher=sub)


def build_patcher(engine="gen", xfade_ms=20):
    """Return the patcher dict. engine/xfade_ms only change for control experiments."""
    p = Patch()

    # --- UI -----------------------------------------------------------------
    p.raw({"maxclass": "panel", "numinlets": 1, "numoutlets": 0, "background": 1, "mode": 0,
           "bgcolor": BG, "border": 0, "rounded": 0,
           "patching_rect": [700.0, 10.0, 60.0, 30.0], "presentation": 1,
           "presentation_rect": [0.0, 0.0, W, H], "ignoreclick": 1})
    p.raw({"maxclass": "panel", "numinlets": 1, "numoutlets": 0, "background": 1, "mode": 0,
           "bgcolor": SCREEN, "border": 1, "bordercolor": [0.25, 0.27, 0.3, 1.0],
           "rounded": 6, "patching_rect": [770.0, 10.0, 60.0, 30.0], "presentation": 1,
           "presentation_rect": [134.0, 26.0, 188.0, 134.0], "ignoreclick": 1})
    p.comment("SYNC DELAY", [700.0, 50.0, 100.0, 20.0], [8.0, 4.0, 120.0, 20.0],
              fontsize=13.0, fontface=1, textcolor=GREY, fontname="Arial Bold")
    p.comment("100% WET", [700.0, 75.0, 80.0, 20.0], [234.0, 4.0, 88.0, 20.0],
              fontsize=12.0, fontface=1, textcolor=AMBER, textjustification=2,
              fontname="Arial Bold")

    dial = p.raw({
        "maxclass": "live.dial", "varname": "Division",
        "numinlets": 1, "numoutlets": 2, "outlettype": ["", "float"],
        "parameter_enable": 1,
        "patching_rect": [20.0, 300.0, 110.0, 120.0],
        "presentation": 1, "presentation_rect": [10.0, 28.0, 116.0, 132.0],
        "showname": 0, "fontsize": 13.0,
        "activedialcolor": AMBER, "activeneedlecolor": AMBER,
        "annotation": f"Tempo-synced note division ({len(ENUM_LABELS)} positions).",
        "saved_attribute_attributes": {"valueof": {
            "parameter_longname": "Division",
            "parameter_shortname": "Division",
            "parameter_type": 2,  # enum: integer steps only
            "parameter_enum": ENUM_LABELS,
            "parameter_mmin": 0.0,
            "parameter_mmax": float(len(ENUM_LABELS) - 1),
            "parameter_initial_enable": 1,
            "parameter_initial": [DEFAULT_INDEX],
            "parameter_modmode": 0,
        }},
    })
    disp_div = p.comment("1/4", [520.0, 520.0, 120.0, 40.0], [140.0, 30.0, 176.0, 44.0],
                         fontsize=32.0, fontface=1, textcolor=CYAN, textjustification=1,
                         fontname="Arial Bold")
    disp_type = p.comment("NORMAL", [520.0, 570.0, 120.0, 20.0], [140.0, 76.0, 176.0, 20.0],
                          fontsize=12.0, fontface=1, textcolor=AMBER, textjustification=1,
                          fontname="Arial Bold")
    disp_ms = p.comment("--- ms", [520.0, 600.0, 140.0, 26.0], [140.0, 100.0, 176.0, 26.0],
                        fontsize=18.0, fontface=1, textcolor=[0.92, 0.93, 0.95, 1.0],
                        textjustification=1, fontname="Arial Bold")
    disp_bpm = p.comment("--- BPM", [520.0, 640.0, 140.0, 20.0], [140.0, 132.0, 176.0, 20.0],
                         fontsize=11.0, textcolor=GREY, textjustification=1, fontname="Arial")

    # --- LIVE API: tempo ----------------------------------------------------
    p.comment("LIVE API: live_set tempo", [20.0, 10.0, 200.0, 20.0])
    thisdev = p.obj("live.thisdevice", 1, 3, ["bang", "int", "int"], [20.0, 35.0, 90.0, 22.0])
    tbbb = p.obj("t b b b", 1, 3, ["bang", "bang", "bang"], [20.0, 65.0, 60.0, 22.0])
    msg_path = p.msg("path live_set", [100.0, 95.0, 90.0, 22.0])
    lpath = p.obj("live.path", 1, 3, ["", "", ""], [100.0, 125.0, 80.0, 22.0],
                  saved_object_attributes={"_persistence": 0})
    obs = p.obj("live.observer tempo", 2, 2, ["", ""], [140.0, 160.0, 120.0, 22.0],
                saved_object_attributes={"_persistence": 0})
    defer = p.obj("deferlow", 1, 1, [""], [20.0, 125.0, 60.0, 22.0])
    msg_get = p.msg("get tempo", [20.0, 160.0, 70.0, 22.0])
    lobj = p.obj("live.object", 2, 1, [""], [20.0, 195.0, 80.0, 22.0],
                 saved_object_attributes={"_persistence": 0})
    route_t = p.obj("route tempo", 2, 2, ["", ""], [20.0, 225.0, 80.0, 22.0])
    split_bpm = p.obj("split 20. 999.", 3, 2, ["float", "float"], [140.0, 225.0, 100.0, 22.0])

    # [t b b b] fires right to left: 1) path  2) dial re-sends its value  3) get tempo
    p.wire(thisdev, 0, tbbb, 0)
    p.wire(tbbb, 2, msg_path, 0)
    p.wire(msg_path, 0, lpath, 0)
    p.wire(lpath, 1, obs, 1)      # middle outlet follows the path (new Set / song)
    p.wire(lpath, 0, lobj, 1)     # left outlet: id for live.object
    p.wire(tbbb, 1, dial, 0)      # bang -> dial outputs its current value
    p.wire(tbbb, 0, defer, 0)
    p.wire(defer, 0, msg_get, 0)
    p.wire(msg_get, 0, lobj, 0)
    p.wire(lobj, 0, route_t, 0)   # "tempo 120."
    p.wire(route_t, 0, split_bpm, 0)
    p.wire(obs, 0, split_bpm, 0)  # bare value from the observer

    # --- MATH ---------------------------------------------------------------
    p.comment("MATH: delay_ms = 60000*N / (D*BPM)", [20.0, 270.0, 260.0, 20.0])
    tbpm = p.obj("t b f f b", 1, 4, ["bang", "float", "float", "bang"],
                 [140.0, 260.0, 90.0, 22.0])
    msg_open = p.msg("1", [300.0, 290.0, 30.0, 22.0])
    sprintf_bpm = p.obj("sprintf symout %.2f BPM", 2, 1, [""], [520.0, 260.0, 150.0, 22.0])
    pre_bpm = p.obj("prepend set", 1, 1, [""], [520.0, 290.0, 80.0, 22.0])
    coll = p.obj("coll", 1, 4, ["", "", "", ""], [20.0, 440.0, 60.0, 22.0],
                 saved_object_attributes={"embed": 1, "precision": 6},
                 coll_data={"count": len(DIVS), "data": [
                     {"key": k, "value": [n, d, lbl, typ]}
                     for k, (lbl, typ, n, d) in enumerate(DIVS)]})
    unpk = p.obj("unpack 0 0 s s", 1, 4, ["int", "int", "", ""], [20.0, 470.0, 160.0, 22.0])
    pre_div = p.obj("prepend set", 1, 1, [""], [520.0, 490.0, 80.0, 22.0])
    pre_type = p.obj("prepend set", 1, 1, [""], [620.0, 490.0, 80.0, 22.0])
    pack = p.obj("pack 2 2 0.", 3, 1, [""], [20.0, 510.0, 160.0, 22.0])
    gate = p.obj("gate 1 0", 2, 1, [""], [20.0, 540.0, 60.0, 22.0])  # closed until a valid tempo
    unpk2 = p.obj("unpack 0 0 0.", 1, 3, ["int", "int", "float"], [20.0, 570.0, 160.0, 22.0])
    mul_db = p.obj("* 1.", 2, 1, ["float"], [100.0, 605.0, 40.0, 22.0])
    mul_n = p.obj("* 60000.", 2, 1, ["float"], [20.0, 605.0, 60.0, 22.0])
    div = p.obj("/ 1.", 2, 1, ["float"], [20.0, 640.0, 100.0, 22.0])
    split_ms = p.obj(f"split 0.1 {MAX_DELAY_MS - 500}.", 3, 2, ["float", "float"],
                     [20.0, 670.0, 110.0, 22.0])
    t_ms = p.obj("t f f", 1, 2, ["float", "float"], [20.0, 700.0, 50.0, 22.0])
    sprintf_ms = p.obj("sprintf symout %.3f ms", 2, 1, [""], [520.0, 700.0, 140.0, 22.0])
    pre_ms = p.obj("prepend set", 1, 1, [""], [520.0, 730.0, 80.0, 22.0])

    # valid tempo -> [t b f f b]: 1) open gate  2) BPM display  3) BPM into pack  4) recompute
    p.wire(split_bpm, 0, tbpm, 0)
    p.wire(tbpm, 3, msg_open, 0)
    p.wire(msg_open, 0, gate, 0)
    p.wire(tbpm, 2, sprintf_bpm, 0)
    p.wire(sprintf_bpm, 0, pre_bpm, 0)
    p.wire(pre_bpm, 0, disp_bpm, 0)
    p.wire(tbpm, 1, pack, 2)
    p.wire(tbpm, 0, pack, 0)

    # dial -> coll -> N D label type
    p.wire(dial, 0, coll, 0)
    p.wire(coll, 0, unpk, 0)
    p.wire(unpk, 3, pre_type, 0)
    p.wire(pre_type, 0, disp_type, 0)
    p.wire(unpk, 2, pre_div, 0)
    p.wire(pre_div, 0, disp_div, 0)
    p.wire(unpk, 1, pack, 1)      # D (cold)
    p.wire(unpk, 0, pack, 0)      # N (hot) -> recompute

    p.wire(pack, 0, gate, 1)
    p.wire(gate, 0, unpk2, 0)
    p.wire(unpk2, 2, mul_db, 1)   # BPM (cold)
    p.wire(unpk2, 1, mul_db, 0)   # D -> D*BPM
    p.wire(mul_db, 0, div, 1)     # divisor (cold)
    p.wire(unpk2, 0, mul_n, 0)    # N -> 60000*N
    p.wire(mul_n, 0, div, 0)      # -> delay_ms
    p.wire(div, 0, split_ms, 0)
    p.wire(split_ms, 0, t_ms, 0)
    p.wire(t_ms, 1, sprintf_ms, 0)
    p.wire(sprintf_ms, 0, pre_ms, 0)
    p.wire(pre_ms, 0, disp_ms, 0)

    # --- ENGINE: two read heads A/B + crossfade -------------------------------
    p.comment(f"ENGINE: new time -> inactive head, {xfade_ms} ms crossfade",
              [20.0, 760.0, 330.0, 20.0])
    change = p.obj("change -1.", 1, 3, ["", "int", "int"], [20.0, 785.0, 70.0, 22.0])
    speed = p.obj(f"speedlim {SPEEDLIM_MS}", 2, 1, [""], [20.0, 815.0, 70.0, 22.0])
    tbbf = p.obj("t b b f", 1, 3, ["bang", "bang", "float"], [20.0, 845.0, 70.0, 22.0])
    fstore = p.obj("f", 2, 1, ["float"], [200.0, 935.0, 40.0, 22.0])
    counter = p.obj("counter 0 1", 5, 4, ["int", "", "", "int"], [100.0, 875.0, 80.0, 22.0])
    tibi = p.obj("t i b i", 1, 3, ["int", "bang", "int"], [100.0, 905.0, 70.0, 22.0])
    plus1 = p.obj("+ 1", 2, 1, ["int"], [260.0, 935.0, 40.0, 22.0])
    gate2 = p.obj("gate 2", 2, 2, ["", ""], [200.0, 965.0, 70.0, 22.0])
    msg_x = p.msg(f"$1 {xfade_ms}", [100.0, 935.0, 60.0, 22.0])
    del_unmute = p.obj(f"delay {UNMUTE_DELAY_MS}", 2, 1, ["bang"], [20.0, 875.0, 60.0, 22.0])
    msg_unmute = p.msg(f"1 {xfade_ms}", [20.0, 905.0, 50.0, 22.0])
    sig_a = p.obj("sig~ 500.", 1, 1, ["signal"], [200.0, 995.0, 70.0, 22.0])
    sig_b = p.obj("sig~ 500.", 1, 1, ["signal"], [280.0, 995.0, 70.0, 22.0])
    line_x = p.obj("line~", 2, 2, ["signal", "bang"], [100.0, 995.0, 50.0, 22.0])
    gain_a = p.obj("!-~ 1.", 2, 1, ["signal"], [100.0, 1025.0, 50.0, 22.0])
    line_m = p.obj("line~", 2, 2, ["signal", "bang"], [20.0, 995.0, 50.0, 22.0])

    p.wire(t_ms, 0, change, 0)
    p.wire(change, 0, speed, 0)
    p.wire(speed, 0, tbbf, 0)
    p.wire(tbbf, 2, fstore, 1)    # 1) store the time
    p.wire(tbbf, 1, counter, 0)   # 2) toggle the active head (0=A, 1=B)
    p.wire(tbbf, 0, del_unmute, 0)  # 3) (re)schedule the initial unmute
    p.wire(del_unmute, 0, msg_unmute, 0)
    p.wire(msg_unmute, 0, line_m, 0)
    p.wire(counter, 0, tibi, 0)
    p.wire(tibi, 2, plus1, 0)     # a) select the gate outlet
    p.wire(plus1, 0, gate2, 0)
    p.wire(tibi, 1, fstore, 0)    # b) time -> selected head
    p.wire(fstore, 0, gate2, 1)
    p.wire(gate2, 0, sig_a, 0)
    p.wire(gate2, 1, sig_b, 0)
    p.wire(tibi, 0, msg_x, 0)     # c) crossfade to the new head
    p.wire(msg_x, 0, line_x, 0)
    p.wire(line_x, 0, gain_a, 0)

    # --- AUDIO (stereo) -------------------------------------------------------
    p.comment("AUDIO: independent L and R, 100% wet, no feedback", [420.0, 760.0, 300.0, 20.0])
    plugin = p.obj("plugin~", 2, 2, ["signal", "signal"], [420.0, 785.0, 160.0, 22.0])
    plugout = p.obj("plugout~", 2, 2, ["signal", "signal"], [420.0, 1185.0, 160.0, 22.0])
    chan = {}
    for c, x0, pin in (("L", 420.0, 0), ("R", 560.0, 1)):
        if engine == "gen":
            delay = gen_delay(p, [x0, 1060.0, 110.0, 22.0])
            p.wire(plugin, pin, delay, 0)
            p.wire(sig_a, 0, delay, 1)  # head A time (signal, ms)
            p.wire(sig_b, 0, delay, 2)  # head B time (signal, ms)
        else:  # control experiment only: tapout~ has a one-signal-vector minimum delay
            tin = p.obj(f"tapin~ {MAX_DELAY_MS}", 1, 1, ["tapconnect"], [x0, 845.0, 90.0, 22.0])
            delay = p.obj("tapout~ 500. 500.", 2, 2, ["signal", "signal"],
                          [x0, 1060.0, 110.0, 22.0])
            p.wire(plugin, pin, tin, 0)
            p.wire(tin, 0, delay, 0)
            p.wire(sig_a, 0, delay, 0)
            p.wire(sig_b, 0, delay, 1)
        ma = p.obj("*~", 2, 1, ["signal"], [x0, 1095.0, 40.0, 22.0])
        mb = p.obj("*~", 2, 1, ["signal"], [x0 + 60.0, 1095.0, 40.0, 22.0])
        mm = p.obj("*~", 2, 1, ["signal"], [x0, 1135.0, 40.0, 22.0])
        p.wire(delay, 0, ma, 0)
        p.wire(gain_a, 0, ma, 1)    # A * (1-x)
        p.wire(delay, 1, mb, 0)
        p.wire(line_x, 0, mb, 1)    # B * x
        p.wire(ma, 0, mm, 0)
        p.wire(mb, 0, mm, 0)        # A + B (signals sum at the inlet)
        p.wire(line_m, 0, mm, 1)    # master (initial mute)
        p.wire(mm, 0, plugout, pin)
        chan[c] = dict(delay=delay, master=mm)

    # Scripting names used by the in-Max test suite (tests/max/runner.js)
    names = dict(pre_div=pre_div, pre_type=pre_type, pre_ms=pre_ms, pre_bpm=pre_bpm,
                 gate2=gate2, thisdev=thisdev, path=lpath, observer=obs, liveobject=lobj,
                 split_bpm=split_bpm, tbpm=tbpm, coll=coll, div=div, split_ms=split_ms,
                 t_ms=t_ms, sig_a=sig_a, sig_b=sig_b, line_x=line_x, line_m=line_m,
                 gain_a=gain_a, plugin=plugin, plugout=plugout, disp_div=disp_div,
                 disp_type=disp_type, disp_ms=disp_ms, disp_bpm=disp_bpm,
                 delay_L=chan["L"]["delay"], delay_R=chan["R"]["delay"],
                 master_L=chan["L"]["master"], master_R=chan["R"]["master"])
    by_id = {b["box"]["id"]: b["box"] for b in p.boxes}
    for key, oid in names.items():
        by_id[oid].setdefault("varname", "sd_" + key)

    return {"patcher": {
        "fileversion": 1,
        "appversion": {"major": 9, "minor": 0, "revision": 8, "architecture": "x64",
                       "modernui": 1},
        "classnamespace": "box",
        "rect": [60.0, 80.0, 980.0, 820.0],
        "openrect": [0.0, 0.0, W, H],
        "bglocked": 0,
        "openinpresentation": 1,
        "default_fontsize": 10.0,
        "default_fontface": 0,
        "default_fontname": "Arial Bold",
        "gridonopen": 1,
        "gridsize": [8.0, 8.0],
        "gridsnaponopen": 1,
        "objectsnaponopen": 1,
        "statusbarvisible": 2,
        "toolbarvisible": 1,
        "lefttoolbarpinned": 0,
        "toptoolbarpinned": 0,
        "righttoolbarpinned": 0,
        "bottomtoolbarpinned": 0,
        "toolbars_unpinned_last_save": 0,
        "tallnewobj": 0,
        "boxanimatetime": 500,
        "enablehscroll": 1,
        "enablevscroll": 1,
        "devicewidth": W,
        "description": "SYNC DELAY: tempo-synced stereo delay, 100% wet, no feedback",
        "digest": "",
        "tags": "",
        "style": "",
        "subpatcher_template": "",
        "boxes": p.boxes,
        "lines": p.lines,
        "parameters": {dial: ["Division", "Division", 0], "inherited_shortname": 1},
        "dependency_cache": [],
        "latency": 0,
        "autosave": 0,
    }}


def dump_json(patcher):
    # Max writes tab-indented JSON; json.dumps(indent="\t") is equivalent and valid.
    return json.dumps(patcher, indent="\t", ensure_ascii=False)


def amxd_bytes(json_text, fname, device_type=b"aaaa"):
    """.amxd container as written by Max 8.5+/9 (see the factory devices):
    'ampf' u32le(4) <type>  'meta' u32le(4) u32le(0)  'ptch' u32le(n) <mx@c ...>
    mx@c: 'mx@c' u32be(16) u32be(0) u32be(dlst_offset) <json\\0> 'dlst' + one 'dire' entry.
    device_type: b'aaaa' audio effect, b'mmmm' MIDI effect, b'iiii' instrument."""
    payload = json_text.encode("utf-8") + b"\n\0"

    def chunk(tag, data):
        return tag + struct.pack(">I", 8 + len(data)) + data
    fn = fname.encode("utf-8") + b"\0"
    fn += b"\0" * ((4 - len(fn) % 4) % 4)
    dire = (chunk(b"type", b"JSON") + chunk(b"fnam", fn) +
            chunk(b"sz32", struct.pack(">I", len(payload))) +
            chunk(b"of32", struct.pack(">I", 16)) +
            chunk(b"vers", struct.pack(">I", 0)) +
            chunk(b"flag", struct.pack(">I", 0x11)) +
            chunk(b"mdat", struct.pack(">I", MDAT_MAC_EPOCH & 0xFFFFFFFF)))
    dlst = chunk(b"dlst", chunk(b"dire", dire))
    mxc = b"mx@c" + struct.pack(">III", 16, 0, 16 + len(payload)) + payload + dlst
    return (b"ampf" + struct.pack("<I", 4) + device_type +
            b"meta" + struct.pack("<I", 4) + struct.pack("<I", 0) +
            b"ptch" + struct.pack("<I", len(mxc)) + mxc)


def write_device(patcher, out_dir, name="Sync_Delay"):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name + ".maxpat"), "w", encoding="utf-8") as f:
        f.write(dump_json(patcher) + "\n")
    # .amxd: same patcher plus the "project" block with amxdtype 'aaaa' (Audio Effect),
    # as in Live's own "Max Audio Effect.amxd" template.
    dev = json.loads(json.dumps(patcher))
    dev["patcher"]["project"] = {
        "version": 1, "creationdate": 3590052493, "modificationdate": 3590052493,
        "viewrect": [0.0, 0.0, 300.0, 500.0], "autoorganize": 1, "hideprojectwindow": 1,
        "showdependencies": 1, "autolocalize": 0, "contents": {"patchers": {}},
        "layout": {}, "searchpath": {}, "detailsvisible": 0,
        "amxdtype": struct.unpack(">I", b"aaaa")[0], "readonly": 0,
        "devpathtype": 0, "devpath": ".", "sortmode": 0, "viewmode": 0}
    with open(os.path.join(out_dir, name + ".amxd"), "wb") as f:
        f.write(amxd_bytes(dump_json(dev), name + ".amxd"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out-dir", default=DEVICE_DIR, help="output folder (default: device/)")
    ap.add_argument("--engine", choices=["gen", "tap"], default="gen",
                    help="delay engine; 'tap' (tapin~/tapout~) is for control experiments only")
    ap.add_argument("--xfade-ms", type=int, default=20,
                    help="crossfade time; 0 is for the click-detection control experiment only")
    a = ap.parse_args()
    patcher = build_patcher(a.engine, a.xfade_ms)
    write_device(patcher, a.out_dir)
    pt = patcher["patcher"]
    print(f"OK {len(pt['boxes'])} boxes, {len(pt['lines'])} lines -> {a.out_dir}")


if __name__ == "__main__":
    main()
