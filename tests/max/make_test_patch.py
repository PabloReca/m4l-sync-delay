#!/usr/bin/env python3
"""Write the Max test patch that loads the device and runs runner.js.

usage: make_test_patch.py <device> <out.maxpat> <results.json> <sigvs> [bpatcher|open]

  bpatcher  the device (.maxpat) is loaded in a bpatcher inside the test patch
  open      the device (.amxd) is opened by Max as a document beforehand
            (Max's bpatcher cannot host .amxd files, not even Ableton's factory ones)

Paths must not contain spaces (they become [js] arguments); run_max_tests.sh copies
everything into a temporary folder first.
"""
import json
import os
import sys

dev, out, res, vs = sys.argv[1:5]
mode = sys.argv[5] if len(sys.argv) > 5 else "bpatcher"
runner = os.path.join(os.path.dirname(os.path.abspath(out)), "runner.js")


def box(i, cls, text=None, ins=1, outs=1, rect=(20, 20, 200, 22), **kw):
    b = {"id": i, "maxclass": cls, "numinlets": ins, "numoutlets": outs,
         "patching_rect": list(rect)}
    if text is not None:
        b["text"] = text
    b.update(kw)
    return {"box": b}


js_args = f"{runner} {res} {vs}" + (f" {os.path.abspath(dev)}" if mode == "open" else "")
boxes = [
    box("obj-1", "newobj", "loadbang", 1, 1, outlettype=["bang"]),
    box("obj-2", "newobj", "delay 1500", 2, 1, (20, 50, 80, 22), outlettype=["bang"]),
    box("obj-3", "newobj", "js " + js_args, 1, 0, (20, 80, 600, 22)),
    box("obj-4", "newobj", "r sdcap", 0, 1, (300, 20, 60, 22), outlettype=[""]),
    box("obj-5", "newobj", "deferlow", 1, 1, (300, 50, 60, 22), outlettype=[""]),
    box("obj-6", "newobj", "buffer~ sdsrc 13500 2", 1, 2, (20, 120, 160, 22),
        outlettype=["float", "bang"], varname="srcbuf"),
    box("obj-7", "newobj", "buffer~ sdrec 13500 4", 1, 2, (200, 120, 160, 22),
        outlettype=["float", "bang"], varname="recbuf"),
]
if mode == "bpatcher":
    boxes.append(box("obj-8", "bpatcher", None, 1, 0, (20, 160, 330, 169),
                     name=os.path.abspath(dev), varname="dev", embed=0,
                     offset=[0.0, 0.0], viewvisibility=1))
lines = [{"patchline": {"source": [a, o], "destination": [b, i]}} for a, o, b, i in
         [("obj-1", 0, "obj-2", 0), ("obj-2", 0, "obj-3", 0),
          ("obj-4", 0, "obj-5", 0), ("obj-5", 0, "obj-3", 0)]]
patch = {"patcher": {"fileversion": 1,
                     "appversion": {"major": 9, "minor": 0, "revision": 8,
                                    "architecture": "x64", "modernui": 1},
                     "classnamespace": "box", "rect": [50, 50, 700, 400],
                     "boxes": boxes, "lines": lines}}
with open(out, "w") as f:
    json.dump(patch, f, indent=1)
