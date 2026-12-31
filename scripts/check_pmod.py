#!/usr/bin/env python3
"""Is every Pmod plug the one the Pmod Interface Specification draws?  Judged from where the placed pads are, not from
their numbers, so a wrong idea about a footprint's numbering cannot hide here (rev A's did: REVB.md 1.15).

    python3 scripts/check_pmod.py [board ...]       the boards' own files, hardware/<board>.kicad_pcb
    python3 scripts/check_pmod.py --selftest        plant faults, and read rev A's boards: each must be caught

The rule, from the specification 1.3.1, figure 2 (a module's plug; seen from the component side with the pins pointing
left): pin 1 at the top; pins 1 to 6 down the column farther from the board's edge; pins 7 to 12 down the column at the
edge.  Pins 1-4 and 7-10 are I/O, 5 and 11 ground, 6 and 12 the host's 3.3 V.  Turned with the pins, "down" is a quarter
turn from the way they point.  Two things more, so that boards fit side by side: the plug's middle at most 12.7 mm from the
corner on pin 1's side (ports are 0.9 inch apart and a standard module is 0.8 inch wide), and the pins square to the edge.
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
SIZE = 100.0
WANT = {1: "/PMOD1", 2: "/PMOD2", 3: "/PMOD3", 4: "/PMOD4", 5: "GND", 6: "/PMOD_VCC", 7: "/PMOD5", 8: "/PMOD6", 9: "/PMOD7", 10: "/PMOD8", 11: "GND", 12: "/PMOD_VCC"}
NEIGHBOUR = 22.86 - 10.16


def judge(pads):
    """pads: [(x, y, net)] of one plug on a SIZE x SIZE board, y down.  Returns the list of faults."""
    if len(pads) != 12:
        return ["%d pads, not 12" % len(pads)]
    cx, cy = sum(p[0] for p in pads) / 12, sum(p[1] for p in pads) / 12
    d = min(((cx, (-1, 0)), (SIZE - cx, (1, 0)), (cy, (0, -1)), (SIZE - cy, (0, 1))))[1]        # the way the pins point: to the nearest edge
    down = (d[1], -d[0])                                                                     # from pin 1 towards pin 6: left -> down, as in figure 2
    out, bad = {}, []
    for (x, y, net) in pads:
        u, v = (x - cx) * down[0] + (y - cy) * down[1], (x - cx) * d[0] + (y - cy) * d[1]
        k, row = u / 2.54 + 3.5, v / 1.27
        if abs(k - round(k)) > 0.02 or abs(abs(row) - 1) > 0.02 or not 1 <= round(k) <= 6:
            bad.append("a pad at (%.2f, %.2f) is off the 2.54 mm grid of 2 x 6" % (x, y))
            continue
        out[int(round(k)) + (6 if row > 0 else 0)] = net
    for pin, want in sorted(WANT.items()):
        net = out.get(pin, "no pad")
        if net != want and not (want[:5] == "/PMOD" and want != "/PMOD_VCC" and (not net or net.startswith("unconnected"))):       # a line the board does not use
            bad.append("pin %d is %s, must be %s" % (pin, net or "open", want))
    corner = cx if down[0] > 0 else SIZE - cx if down[0] < 0 else cy if down[1] > 0 else SIZE - cy
    if corner > NEIGHBOUR + 0.01:
        bad.append("the plug's middle is %.2f mm from the corner on pin 1's side: over %.1f, a module in the next port does not fit" % (corner, NEIGHBOUR))
    return bad


def plugs(path):
    """{reference: [(x, y, net)]} of the 2 x 6 right-angle plugs in a board file (their pads' own places, turned with the part)."""
    text = open(path).read(); out = {}
    for m in re.finditer(r'\n\t\(footprint "[^"]*PZ254R-12-12P"(.*?)\n\t\)', text, re.S):
        b = m.group(1); at = [float(v) for v in re.search(r"\n\t\t\(at ([-\d. ]+)\)", b).group(1).split()]
        a = math.radians(at[2] if len(at) > 2 else 0); c, s = math.cos(a), math.sin(a)
        ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1); P = []
        for q in re.finditer(r'\n\t\t\(pad "\d+"(.*?)\n\t\t\)', b, re.S):
            x, y = [float(v) for v in re.search(r"\(at ([-\d. ]+)\)", q.group(1)).group(1).split()[:2]]
            n = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', q.group(1))
            P.append((at[0] + x * c + y * s, at[1] - x * s + y * c, n.group(1) if n else ""))
        out[ref] = P
    return out


def check(stem, problems, notes, folder=None):
    import parts
    path = os.path.join(folder or os.path.join(ROOT, "hardware"), stem + ".kicad_pcb")
    found = plugs(path); n = 0
    for ref, P in sorted(found.items()):
        bad = judge(P); n += not bad
        problems += ["%s: %s: %s" % (stem, ref, b) for b in bad]
    if stem != "amod_p" and len(found) != 1:
        problems.append("%s: %d Pmod plugs, not one" % (stem, len(found)))
    if n:
        notes.append("%s: the Pmod plug's pads are where the specification's figure 2 puts them, pin by pin" % stem)
    return parts.BOARDS[stem]


def selftest():
    good = [(10.72 - 6.35 + 2.54 * (k - 1), 96.5 + dy, WANT[k + off]) for k in range(1, 7) for dy, off in ((-1.27, 0), (1.27, 6))]
    turn = lambda P: [(y, SIZE - x, n) for x, y, n in P]                                       # noqa: E731    a quarter turn of the whole board
    cases = [("to the specification", good, False), ("the same, the board turned a quarter", turn(good), False), ("turned a half", turn(turn(good)), False),
             ("rev A: the six columns reversed", [(21.44 - x, y, n) for x, y, n in good], True), ("the two rows exchanged", [(x, 193.0 - y, n) for x, y, n in good], True),
             ("both (the plug turned over)", [(21.44 - x, 193.0 - y, n) for x, y, n in good], True), ("two lines crossed", [(x, y, {"/PMOD2": "/PMOD3", "/PMOD3": "/PMOD2"}.get(n, n)) for x, y, n in good], True),
             ("an unused line open", [(x, y, "" if n == "/PMOD7" else n) for x, y, n in good], False), ("a ground open", [(x, y, "" if n == "GND" and y < 96 else n) for x, y, n in good], True),
             ("the plug in the second column", [(x + 21.5, y, n) for x, y, n in good], True)]
    ok = True
    for what, P, wrong in cases:
        bad = judge(P); right = bool(bad) == wrong; ok &= right
        print("  %-4s %-40s %s" % ("ok" if right else "FAIL", what, "%d fault(s), e.g. %s" % (len(bad), bad[0]) if bad else "no fault"))
    import parts
    for stem in parts.BOARDS:
        p = os.path.join(ROOT, "revA", stem, stem + ".kicad_pcb")
        if stem != "amod_p" and os.path.exists(p):
            bad = [b for P in plugs(p).values() for b in judge(P)]; ok &= bool(bad)
            print("  %-4s rev A's %-32s %d fault(s)" % ("ok" if bad else "FAIL", stem, len(bad)))
    print("PMOD SELFTEST %s" % ("PASSED" if ok else "FAILED"))
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(0 if selftest() else 1)
    import parts
    pr, no = [], []
    for s in sys.argv[1:] or [b for b in parts.BOARDS if b != "amod_p"]:
        check(s, pr, no)
    print("\n".join(["  " + n for n in no] + ["  FAIL " + p for p in pr]))
    raise SystemExit(1 if pr else 0)
