#!/usr/bin/env python3
"""
SYNC DELAY: validation.

  python3 tools/validate.py                         static checks of device/*.maxpat / *.amxd
  python3 tools/validate.py tests/results/*.json    + evaluate results measured inside Max 9
  python3 tools/validate.py --snapshot-objects      refresh tools/max9_objects.json from
                                                    the local Max installation

Prints PASS/FAIL per check (SKIP when a local Max/Live install is required but absent)
and exits with status 1 if anything fails.
"""
import glob
import json
import os
import re
import struct
import sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEVICE = os.path.join(ROOT, "device")
OBJECT_SNAPSHOT = os.path.join(ROOT, "tools", "max9_objects.json")
MAX_C74 = os.environ.get(
    "MAX_C74", "/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/Max/Max.app/"
    "Contents/Resources/C74")

FAILS = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(name)


def skip(name, why):
    print(f"SKIP {name}  [{why}]")


# ---------------------------------------------------------------------------
# Specification: written independently of src/build.py on purpose
# ---------------------------------------------------------------------------
SPEC_LABELS = ["1/1", "1/2", "1/2 Dotted", "1/2 Triplet", "1/4", "1/4 Dotted", "1/4 Triplet",
               "1/8", "1/8 Dotted", "1/8 Triplet", "1/16", "1/16 Dotted", "1/16 Triplet",
               "1/32", "1/32 Dotted", "1/32 Triplet", "1/64", "1/64 Dotted", "1/64 Triplet",
               "1/128", "1/128 Dotted", "1/128 Triplet",
               "1/256", "1/256 Dotted", "1/256 Triplet"]
NPOS = len(SPEC_LABELS)
BEATS = {"1/1": F(4), "1/2": F(2), "1/4": F(1), "1/8": F(1, 2), "1/16": F(1, 4),
         "1/32": F(1, 8), "1/64": F(1, 16), "1/128": F(1, 32), "1/256": F(1, 64)}
MULT = {"": F(1), "Dotted": F(3, 2), "Triplet": F(2, 3)}


def spec_factor(label):
    """quarter notes * multiplier (exact) for a spec label"""
    parts = label.split(" ")
    return BEATS[parts[0]] * MULT[parts[1] if len(parts) > 1 else ""]


def spec_ms(label, bpm):
    # quarter_note_ms = 60000 / BPM ; delay_ms = quarter_note_ms * beats * multiplier
    return (60000.0 / bpm) * float(spec_factor(label))


# ---------------------------------------------------------------------------
# .amxd container
# ---------------------------------------------------------------------------
# Chunk sequence of the factory Max 9 audio effects
# (C74/packages/Max for Live/patchers/Max Audio Effect/*.amxd).
FACTORY_CHUNK_SIGNATURE = [b"ampf", b"aaaa", b"meta", b"ptch", b"mx@c"]


def parse_amxd(data):
    info = {}
    assert data[0:4] == b"ampf", "magic ampf"
    assert struct.unpack("<I", data[4:8])[0] == 4
    info["type"] = data[8:12]
    pos, chunks, ptch = 12, [], None
    while pos < len(data):
        tag = data[pos:pos + 4]
        ln = struct.unpack("<I", data[pos + 4:pos + 8])[0]
        chunks.append((tag, ln))
        if tag == b"ptch":
            ptch = data[pos + 8:pos + 8 + ln]
        pos += 8 + ln
    info["chunks"] = chunks
    info["exact_size"] = (pos == len(data))
    assert ptch[0:4] == b"mx@c"
    hsz, _zero, off = struct.unpack(">III", ptch[4:16])
    dl = ptch[off:]
    assert dl[0:4] == b"dlst"
    dlen = struct.unpack(">I", dl[4:8])[0]
    info["dlst_len_ok"] = (dlen == len(dl))
    entries, p = [], 8
    while p < dlen:
        assert dl[p:p + 4] == b"dire"
        elen = struct.unpack(">I", dl[p + 4:p + 8])[0]
        e, q = {}, p + 8
        while q < p + elen:
            t = dl[q:q + 4].decode()
            sl = struct.unpack(">I", dl[q + 4:q + 8])[0]
            e[t] = dl[q + 8:q + sl]
            q += sl
        entries.append(e)
        p += elen
    e0 = entries[0]
    sz = struct.unpack(">I", e0["sz32"])[0]
    of = struct.unpack(">I", e0["of32"])[0]
    info["json_bytes"] = ptch[of:of + sz]
    info["sz_of_ok"] = (of == hsz and of + sz == off)
    return info


def chunk_signature(data):
    tags, pos = [data[0:4], data[8:12]], 12
    while pos < len(data):
        tags.append(data[pos:pos + 4])
        ln = struct.unpack("<I", data[pos + 4:pos + 8])[0]
        if data[pos:pos + 4] == b"ptch":
            tags.append(data[pos + 8:pos + 12])
        pos += 8 + ln
    return tags


# ---------------------------------------------------------------------------
# Object classes known to Max 9
# ---------------------------------------------------------------------------
def classes_from_install():
    names = set()
    for f in glob.glob(MAX_C74 + "/docs/refpages/*/*.maxref.xml"):
        names.add(os.path.basename(f)[:-len(".maxref.xml")])
        m = re.search(r'<c74object name="([^"]+)"',
                      open(f, encoding="utf-8", errors="replace").read(4000))
        if m:
            names.add(m.group(1).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
    for f in glob.glob(MAX_C74 + "/**/*.mxo", recursive=True):
        names.add(os.path.basename(f)[:-4])
    return names


def known_classes():
    if os.path.isdir(MAX_C74):
        return classes_from_install(), "local Max installation"
    snap = json.load(open(OBJECT_SNAPSHOT))
    return set(snap["classes"]), f"snapshot of Max {snap['max_version']}"


ALIASES = {"t": "trigger", "f": "float", "i": "int", "del": "delay", "sel": "select",
           "s": "send", "r": "receive", "b": "bangbang"}


def static_checks():
    print("\n== STATIC VALIDATION ==")
    mp_path = os.path.join(DEVICE, "Sync_Delay.maxpat")
    ax_path = os.path.join(DEVICE, "Sync_Delay.amxd")
    # 1. JSON + container
    try:
        mp = json.load(open(mp_path, encoding="utf-8"))
        check("1. Sync_Delay.maxpat is valid JSON", True)
    except Exception as e:
        check("1. Sync_Delay.maxpat is valid JSON", False, str(e))
        return
    data = open(ax_path, "rb").read()
    check("1b. .amxd is NOT a renamed .maxpat (does not start with '{')", data[:1] != b"{",
          data[:16].hex())
    try:
        info = parse_amxd(data)
        check("1c. .amxd container: ampf/aaaa (Audio Effect)", info["type"] == b"aaaa",
              str(info["type"]))
        check("1d. .amxd container: chunk sizes are consistent",
              info["exact_size"] and info["dlst_len_ok"] and info["sz_of_ok"],
              str(info["chunks"]))
        check("1e. same chunk sequence as the factory Max 9 audio effects",
              chunk_signature(data) == FACTORY_CHUNK_SIGNATURE, str(chunk_signature(data)))
        factory = glob.glob(MAX_C74 + "/packages/Max for Live/patchers/Max Audio Effect/*.amxd")
        if factory:
            check("1e'. ...and matches an installed factory .amxd byte layout",
                  chunk_signature(data) == chunk_signature(open(factory[0], "rb").read()))
        else:
            skip("1e'. compare with an installed factory .amxd", "Max not installed")
        dev = json.loads(info["json_bytes"].rstrip(b"\0").decode("utf-8"))
        check("1f. JSON embedded in the .amxd is valid", True)
        check("1g. project.amxdtype = 'aaaa' (Max Audio Effect)",
              dev["patcher"]["project"]["amxdtype"] == struct.unpack(">I", b"aaaa")[0])
        d2 = json.loads(json.dumps(dev))
        d2["patcher"].pop("project")
        check("1h. .amxd patcher is identical to the .maxpat (except the project block)",
              d2 == mp)
    except Exception as e:
        check("1c. .amxd container parses", False, repr(e))
        return

    P = mp["patcher"]
    boxes = {b["box"]["id"]: b["box"] for b in P["boxes"]}

    # 2. every object exists
    known, source = known_classes()
    missing, classes = [], []

    def scan(pt, ctx):
        for b in pt["boxes"]:
            bx = b["box"]
            if bx["maxclass"] == "newobj":
                cls = ALIASES.get(bx["text"].split()[0], bx["text"].split()[0])
                classes.append(cls)
                if ctx != "gen" and cls not in known:  # gen operators are checked in Max
                    missing.append(cls)
            else:
                classes.append(bx["maxclass"])
                if bx["maxclass"] not in known and bx["maxclass"] not in (
                        "message", "comment", "codebox"):
                    missing.append(bx["maxclass"])
            if "patcher" in bx:
                scan(bx["patcher"],
                     "gen" if bx["patcher"].get("classnamespace") == "dsp.gen" else ctx)
    scan(P, "max")
    check(f"2. every object exists in Max 9 ({source})", not missing,
          f"missing: {sorted(set(missing))}" if missing else f"{len(set(classes))} classes")

    # 3. patch cords
    bad = []

    def scan_lines(pt):
        bb = {b["box"]["id"]: b["box"] for b in pt["boxes"]}
        for ln in pt["lines"]:
            s, so = ln["patchline"]["source"]
            d, di = ln["patchline"]["destination"]
            if s not in bb or d not in bb:
                bad.append((s, d, "id"))
                continue
            if so >= bb[s]["numoutlets"]:
                bad.append((s, so, "outlet"))
            if di >= bb[d]["numinlets"]:
                bad.append((d, di, "inlet"))
        for b in pt["boxes"]:
            if "patcher" in b["box"]:
                scan_lines(b["box"]["patcher"])
    scan_lines(P)
    check("3. every patch cord points to a valid id/outlet/inlet", not bad, str(bad[:5]))
    ids = [b["box"]["id"] for b in P["boxes"]]
    check("3b. object ids are unique", len(ids) == len(set(ids)))

    # 4. Live API wiring
    def by_text(t):
        return [b for b in boxes.values() if b.get("text", "").startswith(t)]
    lines = [(tuple(ln["patchline"]["source"]), tuple(ln["patchline"]["destination"]))
             for ln in P["lines"]]

    def has(src, so, dst, di):
        return ((src, so), (dst, di)) in lines
    td = by_text("live.thisdevice")[0]["id"]
    lp = by_text("live.path")[0]["id"]
    ob = by_text("live.observer tempo")[0]["id"]
    lo = [b for b in boxes.values() if b.get("text") == "live.object"][0]["id"]
    mpth = [b for b in boxes.values() if b.get("text") == "path live_set"][0]["id"]
    sp = by_text("split 20. 999.")[0]["id"]
    check("4a. live.thisdevice -> ... -> 'path live_set' -> live.path",
          has(mpth, 0, lp, 0) and any(has(td, 0, b, 0) for b in boxes))
    check("4b. live.path middle outlet (follows the path) -> live.observer tempo right inlet",
          has(lp, 1, ob, 1))
    check("4c. live.path left outlet -> live.object ('get tempo'); both -> split 20. 999.",
          has(lp, 0, lo, 1) and has(ob, 0, sp, 0))

    # 5/7. dial positions
    dial = [b for b in boxes.values() if b["maxclass"] == "live.dial"]
    check("5a. a single selection control (live.dial)", len(dial) == 1 and not [
        b for b in boxes.values() if b["maxclass"] in (
            "live.tab", "live.menu", "live.toggle", "live.button", "live.numbox", "umenu",
            "toggle", "button", "number", "flonum", "dial", "slider", "live.slider")])
    v = dial[0]["saved_attribute_attributes"]["valueof"]
    check("5b. enum parameter (type 2) -> integer positions only", v["parameter_type"] == 2)
    check(f"5c. exactly {NPOS} positions, in spec order", v["parameter_enum"] == SPEC_LABELS,
          f"{len(v['parameter_enum'])} positions")
    check(f"5d. range 0..{NPOS - 1}",
          v["parameter_mmax"] == NPOS - 1 and v.get("parameter_mmin", 0) == 0)
    check("7. '1/1' appears exactly once (no dotted/triplet)",
          sum(1 for x in v["parameter_enum"] if x == "1/1" or x.startswith("1/1 ")) == 1)

    # 6. math: coll table (N/D) against the spec
    coll = by_text("coll")[0]["coll_data"]["data"]
    check(f"6a. coll has {NPOS} entries", [e["key"] for e in coll] == list(range(NPOS)))
    errs = []
    print("     idx  division         beats*mult   ms@120   ms@90")
    for e in coll:
        n, d, lbl, typ = e["value"]
        exp_label = SPEC_LABELS[e["key"]]
        f = F(n, d)
        if f != spec_factor(exp_label):
            errs.append((e["key"], f, spec_factor(exp_label)))
        t = "" if typ == "NORMAL" else " " + typ.capitalize()
        if lbl + t != exp_label:
            errs.append((e["key"], lbl + t, exp_label))
        print(f"     {e['key']:>3}  {exp_label:<15} {str(f):>10}  {60000 * n / (d * 120):>9.4f} "
              f"{60000 * n / (d * 90):>9.4f}")
    check("6b. N/D of every position == quarter notes * multiplier (exact arithmetic)",
          not errs, str(errs))

    # 8/9. signal graph: independent stereo, no dry, no feedback
    adj = {}
    for (s, so), (d, di) in lines:
        adj.setdefault(s, []).append((so, d, di))
    pin = by_text("plugin~")[0]["id"]
    pout = by_text("plugout~")[0]["id"]
    gens = {b["id"] for b in boxes.values() if b.get("text", "").startswith("gen~")}

    def reach(start_id, start_outlet, avoid):
        seen, hits = set(), set()
        stack = [(d, di) for so, d, di in adj.get(start_id, []) if so == start_outlet]
        while stack:
            n, ni = stack.pop()
            if n == pout:
                hits.add(ni)
                continue
            if n in avoid or n in seen:
                continue
            seen.add(n)
            stack.extend((d, di) for _, d, di in adj.get(n, []))
        return hits
    dry_l, dry_r = reach(pin, 0, gens), reach(pin, 1, gens)
    check("9a. NO dry path: plugin~ cannot reach plugout~ without going through the delay line",
          not dry_l and not dry_r, f"L->{dry_l} R->{dry_r}")
    g_l = [d for so, d, di in adj[pin] if so == 0]
    g_r = [d for so, d, di in adj[pin] if so == 1]
    out_l = reach(g_l[0], 0, set()) | reach(g_l[0], 1, set())
    out_r = reach(g_r[0], 0, set()) | reach(g_r[0], 1, set())
    check("8a. input L -> delay L -> output L only (and R -> R)",
          len(g_l) == 1 and len(g_r) == 1 and g_l != g_r and out_l == {0} and out_r == {1},
          f"L->{out_l} R->{out_r}")
    color, cycles = {}, []

    def dfs(n):
        color[n] = 1
        for _, d, _ in adj.get(n, []):
            if color.get(d) == 1:
                cycles.append((n, d))
            elif not color.get(d):
                dfs(d)
        color[n] = 2
    for n in list(boxes):
        if not color.get(n):
            dfs(n)
    check("9b. NO feedback: the patcher graph has no cycles", not cycles, str(cycles[:3]))
    code = [b["box"]["code"] for g in gens for b in boxes[g]["patcher"]["boxes"]
            if b["box"]["maxclass"] == "codebox"]
    ok = all(re.search(r"dl\.write\(in1\)", c) and c.count(".write(") == 1 and
             "out1" not in c.split("dl.write")[1] and "History" not in c for c in code)
    check("9c. NO feedback inside gen~: the delay line only ever writes the input (in1)",
          ok and len(code) == 2)
    check("9d. 100% WET: no dry/wet mixing objects", not by_text("live.drywet") and
          not by_text("matrix~"))


# ---------------------------------------------------------------------------
def dynamic_checks(path):
    r = json.load(open(path))
    m = r["meta"]
    print(f"\n== MEASURED IN MAX {m.get('max_version')} ({os.path.basename(path)}) ==")
    print(f"   loaded: {m.get('loaded_name') or m.get('loaded_filepath')} via {m.get('opened_via')}"
          f", sr={m.get('sr')} sigvs={m.get('sigvs')}")
    check("D0. no errors in the test runner", not r["errors"], str(r["errors"][:3]))
    newobj = [o for o in r["objects"] if o["maxclass"] == "newobj"]
    check("D2. Max instantiated every object (no broken 'newobj' boxes)",
          bool(r["objects"]) and not newobj, f"{len(r['objects'])} objects; broken: {newobj[:3]}")
    mp = json.load(open(os.path.join(DEVICE, "Sync_Delay.maxpat")))["patcher"]
    nl = len(mp["lines"])
    check("D3. Max created every patch cord in the file", r["connections"].get("loaded") == nl,
          f"{r['connections'].get('loaded')} / {nl}")
    check(f"D5. the loaded parameter has the {NPOS} spec positions",
          m.get("dial_range") == SPEC_LABELS and m.get("dial_type") == 2)
    check("D4a. no delay is computed before a valid tempo arrives",
          not [c for c in r["pre_bpm"] if c[0] in ("ms", "tapA", "tapB")], str(r["pre_bpm"]))
    bad, n = [], 0
    for x in r["logic"]:
        n += 1
        lbl = SPEC_LABELS[x["idx"]]
        exp = spec_ms(lbl, x["bpm"])
        got = x["ms"][0] if x["ms"] else None
        if got is None or abs(got - exp) > 1e-9 * exp:
            bad.append(("ms", x["bpm"], lbl, got, exp))
        if x["dial"] != [x["idx"]]:
            bad.append(("dial", x["idx"], x["dial"]))
        div = lbl.split(" ")[0]
        typ = lbl.split(" ")[1].upper() if " " in lbl else "NORMAL"
        if x["disp_div"] != [div] or x["disp_type"] != [typ]:
            bad.append(("disp", lbl, x["disp_div"], x["disp_type"]))
        if x["disp_ms"] != [f"{exp:.3f} ms"]:
            bad.append(("disp_ms", lbl, x["bpm"], x["disp_ms"], f"{exp:.3f} ms"))
    check(f"D6. {n} combinations ({NPOS} positions x 7 tempos): ms, dial and displays correct "
          f"(relative error < 1e-9)", n == NPOS * 7 and not bad, str(bad[:4]))
    worst = max(abs(x["ms"][0] - spec_ms(SPEC_LABELS[x["idx"]], x["bpm"])) /
                spec_ms(SPEC_LABELS[x["idx"]], x["bpm"]) for x in r["logic"] if x["ms"])
    print(f"     max relative error vs the formula in double precision: {worst:.3e}")
    bpm_disp = {x["bpm"]: x["disp_bpm"] for x in r["logic"] if x["disp_bpm"]}
    check("D6b. BPM display", all(v == [f"{b:.2f} BPM"] for b, v in bpm_disp.items()),
          str(bpm_disp))
    inv = [(x["bpm"], [c for c in x["caps"] if c[0] in ("ms", "tapA", "tapB", "disp_bpm")])
           for x in r["invalid_bpm"]]
    check("D4b. invalid tempos (0, -10, 19.99, 1000, 5000) are ignored",
          all(not c for _, c in inv), str(inv))
    print("     non-integer dial input -> emitted position: " +
          ", ".join(f"{x['input']}->{x['dial']}" for x in r["dial_float"]))
    check(f"D5b. the dial only emits integer positions 0..{NPOS - 1}",
          all(x["dial"] and isinstance(x["dial"][0], int) and 0 <= x["dial"][0] <= NPOS - 1
              for x in r["dial_float"]))
    sr = m["sr"]
    for a in r["audio"]:
        lbl = SPEC_LABELS[a["idx"]]
        exp = spec_ms(lbl, a["bpm"]) * sr / 1000.0
        res = []
        for ch_in, ch_out, amp in (("inL", "outL", 1.0), ("inR", "outR", -0.5)):
            i0 = a["ch"][ch_in][0][0]
            o = a["ch"][ch_out]
            s = sum(v for _, v in o)
            c = sum(k * v for k, v in o) / s if s else float("nan")
            span = (min(k for k, _ in o) - i0, max(k for k, _ in o) - i0) if o else (None, None)
            ok = (bool(o) and abs((c - i0) - exp) < 0.01 and abs(s - amp) < 1e-5 and
                  span[0] >= exp - 3 and span[1] <= exp + 3)
            res.append((ok, ch_out, c - i0, s, span))
        check(f"D8. audio {lbl} @ {a['bpm']} BPM: expected {exp:.4f} samples",
              all(x[0] for x in res) and not a.get("too_many"),
              "; ".join(f"{x[1]}: measured {x[2]:.4f}, gain {x[3]:.6f}, "
                        f"non-zero samples in [{x[4][0]},{x[4][1]}]" for x in res))
    st = r["switch_test"]
    if st:
        for ch in ("ch3", "ch4"):
            h = {int(k): v for k, v in st[ch]["d2_per_100ms"].items()}
            onset = st[ch]["first_nonzero"] // (sr // 10)
            rest = {k: v for k, v in h.items() if k != onset}
            w = max(rest.values())
            # bound: max 2nd difference of a pure 0.5-amplitude sine (220/330 Hz) ~ 4e-4 / 9e-4
            check(f"D10. switching with continuous audio ({'L' if ch == 'ch3' else 'R'}): "
                  f"no clicks (max |2nd difference| = {w:.5f} < 0.003)", w < 0.003,
                  f"worst 100 ms block: {max(rest, key=rest.get)}; onset excluded: {onset}")
        a_ = [x[0] for x in st["tapA"]]
        b_ = [x[0] for x in st["tapB"]]
        written = {round(x, 4) for x in a_ + b_}
        expected = {375.0, 83.3333, 93.75, 2000.0, 10.4167, 9.0909}
        check("D10b. the scheduled switches happened during the recording "
              "(1/8D, fast 1/16T->1/32D, 1/1, 1/128T, tempo change to 137.5 BPM)",
              expected <= written, f"written: {sorted(written)}")
        print(f"     times written to head A: {a_}")
        print(f"     times written to head B: {b_}")


def snapshot_objects():
    if not os.path.isdir(MAX_C74):
        sys.exit(f"Max not found at {MAX_C74} (set MAX_C74)")
    version = "unknown"
    plist = os.path.join(os.path.dirname(os.path.dirname(MAX_C74)), "Info.plist")
    if os.path.exists(plist):
        m = re.search(r"<key>CFBundleShortVersionString</key>\s*<string>([^<]+)</string>",
                      open(plist).read())
        version = m.group(1).split(" ")[0] if m else version
    json.dump({"max_version": version, "classes": sorted(classes_from_install())},
              open(OBJECT_SNAPSHOT, "w"), indent=0)
    print(f"wrote {OBJECT_SNAPSHOT}")


if __name__ == "__main__":
    if "--snapshot-objects" in sys.argv:
        snapshot_objects()
        sys.exit(0)
    static_checks()
    for p in sys.argv[1:]:
        dynamic_checks(p)
    print("\nSUMMARY:", "ALL OK" if not FAILS else f"{len(FAILS)} FAILED: {FAILS}")
    sys.exit(1 if FAILS else 0)
