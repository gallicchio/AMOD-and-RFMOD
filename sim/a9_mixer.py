#!/usr/bin/env python3
"""AMOD-A a9, the MC1496 mixer, transistor by transistor: does it mix?  Rev A's did not (REVB 1.4: no tail current).

    python3 sim/a9_mixer.py

Both boards' own netlists (revA/amod_a/amod_a_tiles.json, out/amod_a_tiles.json) in ngspice, from the library KiCad brings
along.  The MC1496 is its data sheet's circuit: a quad, a pair, two current sources and a bias diode with 500 ohm to pin 14
each.  The transistors are ordinary small ones, so the bias voltages and the gain are good to some 5 %; the leakage of a real
chip comes from its mismatches, which this has none of.
"""
import ctypes, json, sys, os, glob
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = next(iter(glob.glob(os.path.expanduser("~/.local/kicad10/AppDir/shared/lib/libngspice.so.0")) + glob.glob("/usr/lib/*/libngspice.so.0")), None)
if not LIB:
    raise SystemExit("no libngspice: install KiCad or libngspice0")
ng = ctypes.CDLL(LIB); out = []
CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
SD = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)
EX = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
c1 = CB(lambda s, i, u: out.append(s.decode(errors="replace")) or 0); c2 = CB(lambda s, i, u: 0); ex = EX(lambda *a: 0)
ng.ngSpice_Init(c1, c2, ex, None, None, None, None)
class VI(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("type", ctypes.c_int), ("flags", ctypes.c_short), ("real", ctypes.POINTER(ctypes.c_double)), ("cpx", ctypes.c_void_p), ("n", ctypes.c_int)]
ng.ngGet_Vec_Info.restype = ctypes.POINTER(VI)
def vec(n):
    v = ng.ngGet_Vec_Info(n.encode())
    return np.array(v.contents.real[:v.contents.n]) if v else None
def cmd(s): return ng.ngSpice_Command(s.encode())
def run(lines):
    arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
    ng.ngSpice_Circ(arr)
VAL = lambda v: v.replace("k", "e3") if v.endswith("k") else v
def deck(path, vp, vm, rf, lo, frf, flo, rework=False):
    t = [q for q in json.load(open(path))["tiles"] if q["id"] == "a9"][0]
    if rework:                                   # the rev A rework: R904 from BIAS to ground in place of -5 V
        [p for p in t["parts"] if p["ref"] == "R904"][0]["pins"]["2"] = "GND"
    N = lambda n: {"GND": "0", "-5V": "vee", "/a9_VS": "vs"}.get(n, n.replace("/a9_", "").lower())
    L = ["a9", ".model q npn(is=2e-16 bf=100 vaf=80 rb=100 re=2 cje=0.6p cjc=0.6p tf=0.15n)", "Vp vs 0 %g" % vp, "Vm vee 0 %g" % vm,
         "Vrf srf 0 sin(0 %g %g)" % (rf, frf), "Rrf srf rf 50", "Vlo slo 0 sin(0 %g %g)" % (lo, flo), "Rlo slo lo 50"]
    for p in t["parts"]:
        r, q = p["ref"], p["pins"]
        if r[0] in "RC":
            L.append("%s %s %s %s" % (r, N(q["1"]), N(q["2"]), VAL(p["value"])))
        elif r[0] == "U":
            P = {k: N(v) for k, v in q.items()}
            # MC1496 (its data sheet's figure "circuit schematic"): two current sources and a diode on pin 5, 500 ohm to VEE each
            L += ["Q7 %s %s e7 q" % (P["2"], P["5"]), "R7 e7 %s 500" % P["14"], "Q8 %s %s e8 q" % (P["3"], P["5"]), "R8 e8 %s 500" % P["14"],
                  "Q9 %s %s e9 q" % (P["5"], P["5"]), "R9 e9 %s 500" % P["14"],
                  "Q5 c5 %s %s q" % (P["1"], P["2"]), "Q6 c6 %s %s q" % (P["4"], P["3"]),
                  "Q1 %s %s c5 q" % (P["6"], P["8"]), "Q2 %s %s c5 q" % (P["12"], P["10"]), "Q3 %s %s c6 q" % (P["6"], P["10"]), "Q4 %s %s c6 q" % (P["12"], P["8"])]
    return L + ["Rout if 0 1meg"], t
def case(name, path, vp=5.0, vm=-5.0, rf=0.1, lo=0.3, frf=1.1e6, flo=1.0e6, rework=False):
    L, t = deck(path, vp, vm, rf, lo, frf, flo, rework)
    run(L + [".op", ".end"]); cmd("run")
    v = {n: float(vec(n)[0]) for n in ("outa", "outb", "cara", "carb", "siga", "sigb", "bias", "gain2", "vs", "vee")}
    i5 = (float(vec("e9")[0]) - v["vee"]) / 500; i7 = (float(vec("e7")[0]) - v["vee"]) / 500
    print("%-34s I5 %.2f mA, tail %.2f mA | OUT %.2f/%.2f CAR %.2f SIG %.2f BIAS %.2f | out-car %.2f car-sig %.2f sig-bias %.2f" % (
        name, i5 * 1e3, i7 * 1e3, v["outa"], v["outb"], v["cara"], v["siga"], v["bias"], v["outa"] - v["cara"], v["cara"] - v["siga"], v["siga"] - v["bias"]))
    # settle for 1 ms (C904 is 1 uF), then 100 us: whole periods of every product
    run(L + [".tran 10n 1100u 1000u 10n", ".end"]); cmd("run")
    tt, y = vec("time"), vec("if"); u = np.arange(tt[0], tt[0] + 1e-4 - 5e-9, 1e-8); y = np.interp(u, tt, y); u = u - u[0]
    A = lambda f: abs(2 * np.mean(y * np.exp(-2j * np.pi * f * u)))
    d, s = A(flo - frf if flo > frf else frf - flo), A(flo + frf)
    print("%34s IF: difference %.1f mV, sum %.1f mV, RF %.2f, LO %.2f mV peak; gain per sideband %.3f of the %.0f mV at pin 1" % ("", d * 1e3, s * 1e3, A(frf) * 1e3, A(flo) * 1e3, d / (rf * 0.505), rf * 505))
    return d
B, A_ = os.path.join(ROOT, "out", "amod_a_tiles.json"), os.path.join(ROOT, "revA", "amod_a", "amod_a_tiles.json")
dead = case("rev A, +-5.0 V", A_)
fixed = case("rev A, R904 moved to ground", A_, rework=True)
case("the same, +4.8/-3.9 V", A_, 4.8, -3.9, rework=True)          # rev A's LM2664 inverter with some load
good = case("rev B, +-5.0 V", B)
case("rev B, +4.8/-4.85 V", B, 4.8, -4.85)
case("rev B, RF at +-1 V source", B, rf=1.0)
ok = dead < 1e-4 and good > 0.02 and fixed > 0.02
print("A9 %s" % ("MIXES (rev A's netlist does not, until R904 goes to ground)" if ok else "FAILED"))
sys.exit(0 if ok else 1)
