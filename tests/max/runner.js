// SYNC DELAY: test suite that runs INSIDE Max 9 (classic [js] object).
//
// Gets a reference to the device (bpatcher "dev", or the .amxd document Max opened),
// instruments it through scripting (in memory only; the file is never modified),
// injects tempo values and dial positions, renders audio with the NonRealTime driver
// and writes the results as JSON for tools/validate.py.
//
// jsarguments: [1] results path  [2] signal vector size  [3] device path (open mode)
autowatch = 0;
inlets = 1;
outlets = 0;

var OUT = jsarguments[1];
var SIGVS = jsarguments[2] ? parseInt(jsarguments[2]) : 64;
var OPENPATH = jsarguments[3] || null;
var TOP = this.patcher;
var SR = 48000;
var NPOS = 25;  // dial positions
var R = { meta: {}, objects: [], connections: {}, logic: [], invalid_bpm: [], pre_bpm: [],
          dial_float: [], audio: [], switch_test: {}, errors: [] };
var sub, caps = [], PLAY, REC, DT, SCHED = [], OPEN_TRIES = 0;
var steps = [], stepIdx = 0, task = null;

// Progress log next to the results file (useful when Max hangs on a dialog).
var DBG = [];
function dbg(s) {
    DBG.push(Date.now() + " " + s);
    var f = new File(OUT + ".log", "write", "TEXT"); f.eof = 0;
    f.writestring(DBG.join("\n")); f.close();
}

var PROG = -1;  // ms of audio processed so far (dsptime~)
function anything() {
    // captures from the device: [s sdcap] -> [r sdcap] -> deferlow -> js
    if (messagename === "prog") { PROG = arguments[0]; return; }
    caps.push(arrayfromargs(messagename, arguments));
}

function find(name) {
    var o = sub.getnamed(name);
    if (!o) R.errors.push("not found: " + name);
    return o;
}

var ny = 1300;
function mk() {  // create a scripting helper object inside the device
    var args = arrayfromargs(arguments);
    args.unshift(ny); args.unshift(900);
    ny += 30;
    return sub.newdefault.apply(sub, args);
}

function tap(srcObj, outlet, tag, isSet) {
    var p = mk("prepend", tag);
    if (isSet) {  // "set ..." messages: strip "set" ([prepend] would treat it as its own method)
        var rs = mk("route", "set");
        sub.connect(srcObj, outlet, rs, 0);
        srcObj = rs; outlet = 0;
    }
    var s = mk("s", "sdcap");
    sub.connect(srcObj, outlet, p, 0);
    sub.connect(p, 0, s, 0);
}

function bang() {
    dbg("bang; OPENPATH=" + OPENPATH);
    if (OPENPATH && !sub) {
        // open mode: the .amxd was opened by Max before this patch; hide our own window
        // so the device becomes the front patcher.
        OPEN_TRIES++;
        if (OPEN_TRIES > 10) { R.errors.push("could not find the opened .amxd"); finish(); return; }
        try { TOP.wind.visible = 0; } catch (e) { dbg("hide error " + e); }
        var t0 = new Task(function () {
            sub = max.frontpatcher;
            if (sub && sub.filepath && sub.filepath.indexOf(OPENPATH.split("/").pop()) < 0) sub = null;
            dbg("frontpatcher=" + (sub ? sub.name : "null"));
            bang();
        }, this);
        t0.schedule(2500);
        return;
    }
    try { setup(); } catch (e) { R.errors.push("setup: " + e); finish(); return; }
    task = new Task(runStep, this);
    task.schedule(200);
}

function setup() {
    if (!OPENPATH) sub = TOP.getnamed("dev").subpatcher();
    R.meta.opened_via = OPENPATH ? "document opened by Max (like File > Open)" : "bpatcher";
    try { R.meta.loaded_name = sub.name; } catch (e) {}
    R.meta.max_version = max.version;
    R.meta.sigvs = SIGVS;
    R.meta.sr = SR;

    // --- inventory of objects as Max instantiated them
    var o = sub.firstobject, nconn = 0;
    while (o) {
        var rec = { maxclass: o.maxclass, varname: o.varname };
        try { rec.n_in_cords = o.patchcords.inputs.length; nconn += o.patchcords.inputs.length; } catch (e) {}
        R.objects.push(rec);
        o = o.nextobject;
    }
    R.connections.loaded = nconn;

    // --- positions declared by the parameter
    var dial = find("Division");
    try { R.meta.dial_range = dial.getattr("_parameter_range"); } catch (e) { R.errors.push("range " + e); }
    try { R.meta.dial_type = dial.getattr("_parameter_type"); } catch (e) {}

    // --- instrumentation
    var rcvBpm = mk("r", "sdtest_bpm");
    sub.connect(rcvBpm, 0, find("sd_split_bpm"), 0);
    var rcvDial = mk("r", "sdtest_dial");
    sub.connect(rcvDial, 0, dial, 0);
    tap(dial, 0, "dial");
    tap(find("sd_div"), 0, "ms");
    tap(find("sd_gate2"), 0, "tapA");       // gate 2 -> sig~ A
    tap(find("sd_gate2"), 1, "tapB");       // gate 2 -> sig~ B
    tap(find("sd_pre_div"), 0, "disp_div", true);
    tap(find("sd_pre_type"), 0, "disp_type", true);
    tap(find("sd_pre_ms"), 0, "disp_ms", true);
    tap(find("sd_pre_bpm"), 0, "disp_bpm", true);

    // audio: source (play~) wired to exactly the same destinations as plugin~ (which is
    // silent in standalone Max with NonRealTime); record both inputs and both masters.
    var play = mk("play~", "sdsrc", 2);
    var rec4 = mk("record~", "sdrec", 4);
    var pouts = find("sd_plugin").patchcords.outputs;
    R.meta.plugin_targets = [];
    for (var pi = 0; pi < pouts.length; pi++) {
        sub.connect(play, pouts[pi].srcoutlet, pouts[pi].dstobject, pouts[pi].dstinlet);
        R.meta.plugin_targets.push([pouts[pi].srcoutlet, pouts[pi].dstobject.maxclass, pouts[pi].dstinlet]);
    }
    sub.connect(play, 0, rec4, 0);
    sub.connect(play, 1, rec4, 1);
    sub.connect(find("sd_master_L"), 0, rec4, 2);
    sub.connect(find("sd_master_R"), 0, rec4, 3);
    PLAY = play; REC = rec4;
    var dt = mk("dsptime~"), pp = mk("prepend", "prog"), sp = mk("s", "sdcap");
    sub.connect(dt, 0, pp, 0); sub.connect(pp, 0, sp, 0);
    DT = dt;

    // events scheduled in scheduler time (overdrive + takeover -> audio time)
    var sched = [[1500, 8], [3000, 12], [3020, 13], [3040, 14], [4500, 0], [6000, 21]];
    for (var i = 0; i < sched.length; i++) {
        var d = mk("delay", sched[i][0]);
        var m = mk("message");
        m.message("set", sched[i][1]);
        var s = mk("s", "sdtest_dial");
        sub.connect(d, 0, m, 0); sub.connect(m, 0, s, 0);
        SCHED.push(d);
    }
    // tempo change while audio is running
    var dB = mk("delay", 7000), mB = mk("message"), sB = mk("s", "sdtest_bpm");
    mB.message("set", 137.5);
    sub.connect(dB, 0, mB, 0); sub.connect(mB, 0, sB, 0);
    SCHED.push(dB);
}

// --------------------------------------------------------------------------
// Step machine. A step returning true is retried 5 ms later.
function q(ms, fn) { steps.push([ms, fn]); }
function runStep() {
    if (stepIdx % 20 === 0) dbg("step " + stepIdx + " PROG=" + PROG);
    if (stepIdx >= steps.length) { finish(); return; }
    var st = steps[stepIdx];
    var again = false;
    try { again = st[1](); } catch (e) { R.errors.push("step " + stepIdx + ": " + e); }
    if (again === true) { task.schedule(5); return; }
    stepIdx++;
    task.schedule(st[0]);
}
// Sync marker: it travels the same deferred path as the captures, so once it arrives
// every capture caused before it has arrived too.
var MARK = 0;
function sendMark() { MARK++; messnamed("sdcap", "mark", MARK); }
function waitMark() {
    for (var i = 0; i < caps.length; i++) if (caps[i][0] === "mark" && caps[i][1] === MARK) return false;
    return true;
}
// Wait in AUDIO time (not wall-clock time).
function waitAudio(ms) {
    var target = null;
    return function () {
        DT.message("bang");
        if (PROG < 0) return true;
        if (target === null) target = PROG + ms;
        if (PROG < target) return true;
        target = null;
        return false;
    };
}
function takeCaps() { var c = caps; caps = []; return c; }
function lastOf(c, tag) { var v = null; for (var i = 0; i < c.length; i++) if (c[i][0] === tag) v = c[i].slice(1); return v; }
function allOf(c, tag) { var v = []; for (var i = 0; i < c.length; i++) if (c[i][0] === tag) v.push(c[i].slice(1)); return v; }

// 1) before any tempo arrives the dial must not produce a delay time
q(100, function () {
    takeCaps();
    messnamed("sdtest_dial", 5);
    messnamed("sdtest_dial", 4);
    sendMark();
});
q(100, function () { if (waitMark()) return true; R.pre_bpm = takeCaps(); });

// NonRealTime DSP
q(400, function () {
    messnamed("max", "overdrive", 1);  // required for takeover to sync the scheduler to audio
    messnamed("dsp", "setdriver", "NonRealTime");
    messnamed("dsp", "takeover", 1);
    messnamed("dsp", "sr", SR);
    messnamed("dsp", "sigvs", SIGVS);
    messnamed("dsp", "iovs", Math.max(SIGVS, 512));
    messnamed("dsp", "start");
});
q(1, waitAudio(200));

// 2) logic: every position x several tempos
var BPMS = [20, 60, 90, 120, 133.33, 174, 999];
for (var bi = 0; bi < BPMS.length; bi++) {
    (function (bpm) {
        for (var k = 0; k < NPOS; k++) {
            (function (idx) {
                q(15, function () {
                    takeCaps();
                    messnamed("sdtest_bpm", bpm);
                    messnamed("sdtest_dial", idx);
                    sendMark();
                });
                var t0 = 0;
                q(1, function () {
                    if (!t0) t0 = Date.now();
                    var seen = false;
                    for (var i = 0; i < caps.length; i++) if (caps[i][0] === "dial" && caps[i][1] === idx) seen = true;
                    if ((!seen || waitMark()) && Date.now() - t0 < 3000) return true;
                    var c = takeCaps();
                    R.logic.push({ bpm: bpm, idx: idx, ms: lastOf(c, "ms"), dial: lastOf(c, "dial"),
                                   disp_div: lastOf(c, "disp_div"), disp_type: lastOf(c, "disp_type"),
                                   disp_ms: lastOf(c, "disp_ms"), disp_bpm: lastOf(c, "disp_bpm") });
                });
            })(k);
        }
    })(BPMS[bi]);
}
// 3) invalid tempos must be ignored
var BAD = [0, -10, 19.99, 1000, 5000];
for (var j = 0; j < BAD.length; j++) {
    (function (b) {
        q(1, function () { messnamed("sdtest_bpm", 120); messnamed("sdtest_dial", 4); sendMark(); });
        q(1, waitAudio(100));  // let speedlim deliver any pending value
        q(1, function () { if (waitMark()) return true; takeCaps(); messnamed("sdtest_bpm", b); sendMark(); });
        q(1, waitAudio(100));
        q(1, function () { if (waitMark()) return true; R.invalid_bpm.push({ bpm: b, caps: takeCaps() }); });
    })(BAD[j]);
}
// 4) non-integer input to the dial
var FL = [4.4, 4.6, -3, 30, 24.49];
for (var j2 = 0; j2 < FL.length; j2++) {
    (function (f) {
        q(10, function () { messnamed("sdtest_dial", 10); sendMark(); });
        q(10, function () { if (waitMark()) return true; takeCaps(); messnamed("sdtest_dial", f); sendMark(); });
        q(1, function () {
            if (waitMark()) return true;
            var c = takeCaps();
            R.dial_float.push({ input: f, dial: lastOf(c, "dial"), disp_div: lastOf(c, "disp_div"),
                                disp_type: lastOf(c, "disp_type") });
        });
    })(FL[j2]);
}

// 5) audio: real delay, stereo, dry, feedback
var IL = 4800, IR = 9600;  // impulses: L at 100 ms (amp 1), R at 200 ms (amp -0.5)
function fillImpulses() {
    TOP.getnamed("srcbuf").message("clear");
    var b = new Buffer("sdsrc");
    b.poke(1, IL, 1.0);
    b.poke(2, IR, -0.5);
}
function fillSines() {
    TOP.getnamed("srcbuf").message("clear");
    var b = new Buffer("sdsrc");
    var n = b.framecount(), CH = 48000;
    for (var s0 = 0; s0 < n; s0 += CH) {
        var a = [], c = [], m = Math.min(CH, n - s0);
        for (var i = 0; i < m; i++) {
            a.push(0.5 * Math.sin(2 * Math.PI * 220 * (s0 + i) / SR));
            c.push(0.5 * Math.sin(2 * Math.PI * 330 * (s0 + i) / SR));
        }
        b.poke(1, s0, a); b.poke(2, s0, c);
    }
}
function analyzeImpulses(bpm, idx) {
    var b = new Buffer("sdrec");
    var n = b.framecount();
    var res = { bpm: bpm, idx: idx, frames: n, ch: {} };
    var chans = [[1, "inL"], [2, "inR"], [3, "outL"], [4, "outR"]];
    var CH = 65536;
    for (var c = 0; c < 4; c++) {
        var nz = [];
        for (var s0 = 0; s0 < n; s0 += CH) {
            var m = Math.min(CH, n - s0);
            var arr = b.peek(chans[c][0], s0, m);
            for (var i = 0; i < m; i++) {
                var v = arr[i];
                if (Math.abs(v) > 1e-9) { if (nz.length < 64) nz.push([s0 + i, v]); else res.too_many = true; }
            }
        }
        res.ch[chans[c][1]] = nz;
    }
    R.audio.push(res);
}
var CASES = [[120, 4], [120, 0], [133.33, 9], [174, 13], [999, 21], [120, 22], [999, 24], [60, 2], [20, 0]];
for (var ci = 0; ci < CASES.length; ci++) {
    (function (bpm, idx) {
        q(1, function () {
            messnamed("sdtest_bpm", bpm); messnamed("sdtest_dial", idx);
            fillImpulses();
            TOP.getnamed("recbuf").message("clear");
        });
        q(1, waitAudio(400));
        q(1, function () { REC.message("int", 1); PLAY.message("start"); });
        q(1, waitAudio(13700));
        q(1, function () { REC.message("int", 0); PLAY.message("stop"); analyzeImpulses(bpm, idx); });
    })(CASES[ci][0], CASES[ci][1]);
}

// 6) switching positions / tempo with continuous audio (click detection)
q(1, function () {
    messnamed("sdtest_bpm", 120); messnamed("sdtest_dial", 4);
    fillSines();
    TOP.getnamed("recbuf").message("clear");
});
q(1, waitAudio(400));
q(1, function () {
    takeCaps();
    REC.message("int", 1); PLAY.message("start");
    for (var i = 0; i < SCHED.length; i++) SCHED[i].message("bang");
    R.switch_test.start_audio_ms = PROG;
});
q(1, waitAudio(13700));
q(1, function () {
    REC.message("int", 0); PLAY.message("stop");
    R.switch_test.end_audio_ms = PROG;
    var c = takeCaps();
    R.switch_test.tapA = allOf(c, "tapA"); R.switch_test.tapB = allOf(c, "tapB");
    R.switch_test.ms = allOf(c, "ms");
    var b = new Buffer("sdrec");
    var n = b.framecount(), CH = 65536;
    for (var ch = 3; ch <= 4; ch++) {
        var prev1 = 0, prev2 = 0, worst = 0, worstAt = -1, peak = 0, firstNZ = -1, hist = {};
        for (var s0 = 0; s0 < n; s0 += CH) {
            var m = Math.min(CH, n - s0);
            var arr = b.peek(ch, s0, m);
            for (var i = 0; i < m; i++) {
                var v = arr[i], k = s0 + i;
                if (firstNZ < 0 && Math.abs(v) > 1e-9) firstNZ = k;
                if (k >= 2) {
                    var d2 = Math.abs(v - 2 * prev1 + prev2);  // second difference: spikes on clicks
                    if (d2 > worst) { worst = d2; worstAt = k; }
                    var blk = Math.floor(k / (SR / 10));
                    if (!hist[blk] || d2 > hist[blk]) hist[blk] = d2;
                }
                if (Math.abs(v) > peak) peak = Math.abs(v);
                prev2 = prev1; prev1 = v;
            }
        }
        R.switch_test["ch" + ch] = { worst_d2: worst, worst_at: worstAt, peak: peak,
                                     first_nonzero: firstNZ, d2_per_100ms: hist };
    }
});

function finish() {
    if (task) task.cancel();
    messnamed("dsp", "stop");
    var f = new File(OUT, "write", "TEXT");
    f.eof = 0;
    var s = JSON.stringify(R);
    for (var i = 0; i < s.length; i += 8000) f.writestring(s.substring(i, i + 8000));  // chunked
    f.close();
    post("SDTEST DONE " + OUT + "\n");
    var tq = new Task(function () { messnamed("max", "clean"); messnamed("max", "quit"); }, this);
    tq.schedule(500);
}
