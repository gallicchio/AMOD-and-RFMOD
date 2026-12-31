#!/usr/bin/env python3
"""Do the tile boards go into the hosts we name?  Puts each board's plug into each host's socket, contact by contact, from the
pads' places in both KiCad files, and compares the nets that meet.  README.md's table "Plugging things together" is this script's result.

    python3 scripts/check_mating.py             every tile board, and the one rev A board with a plug (AMOD-A), against every host found beside this repository
    python3 scripts/check_mating.py -v amod_a   and list the twelve contacts

check_pmod.py asks whether our plug follows the specification; this one does not know the specification at all, so the two can
disagree.  Both connectors are right-angle ones on the upper face of boards that lie in one plane, component side up: on either
side the row of pads nearer the opening is the lower row of contacts.
"""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from sexp_parse import parse_file                                                                    # noqa: E402

E5 = os.path.join(ROOT, "..", "ECP5-2ADC-2DAC")
HOSTS = [("ECP5-2ADC-2DAC rev B", os.path.join(E5, "ECP5-2ADC-2DAC.kicad_pcb"), ("J303", "J304")),
         ("ECP5-2ADC-2DAC rev A", os.path.join(E5, "revA", "ECP5-2ADC-2DAC_revA.kicad_pcb"), ("J303", "J304")),
         ("Icepi adapter", os.path.join(ROOT, "icepi_adapter", "IcepiZero_AD9280_AD9708_2x12_Pmod.kicad_pcb"), ("J3",))]
POWER = ("+3V3", "+3.3V", "3V3", "3.3V", "VCC3V3", "/PMOD_VCC", "/3V3", "/3.3V")


_files = {}


def load(path):
    if path not in _files:
        _files[path] = parse_file(path)
    return _files[path]


def behind(path):
    """{net at a connector: the net on the far side of its series resistor}, for a host that has one in every line."""
    nets, out = [], {}
    for fp in load(path).kids("footprint"):
        name = next((q.atom(1) for q in fp.kids("property") if q.atom(0) == "Reference"), "")
        if name.startswith("R"):
            ends = [str(p.first("net").atoms()[-1]) for p in fp.kids("pad") if p.first("net")]
            if len(ends) % 2 == 0 and len(ends) >= 2:
                n = len(ends)
                nets += [(ends[k], ends[n - 1 - k]) for k in range(n // 2)]                 # one resistor, or an array numbered round
    for a, b in nets:
        for x, y in ((a, b), (b, a)):
            if x.startswith("Net-(J") and not y.startswith("Net-("):
                out[x] = y
    return out


def connector(path, ref=None):
    """The 12 contacts of a 2 x 6 connector: {(column, level): net}, the column counted along the opening from the left as one
    looks out of it, the level 0 for the lower row; and the board's outline is only used to find which way it opens."""
    root = load(path)
    ends = []
    for g in root.kids():
        if g.tag.startswith("gr_") and any(q.atom(0) == "Edge.Cuts" for q in g.kids("layer")):
            ends += [(float(q.atom(0)), float(q.atom(1))) for t in ("start", "end", "mid") for q in g.kids(t)]
    x0, x1, y0, y1 = min(p[0] for p in ends), max(p[0] for p in ends), min(p[1] for p in ends), max(p[1] for p in ends)
    for fp in root.kids("footprint"):
        name = next((q.atom(1) for q in fp.kids("property") if q.atom(0) == "Reference"), "")
        if (ref and name != ref) or (not ref and "PZ254R-12-12P" not in str(fp.atom(0))):
            continue
        at = [float(v) for v in fp.first("at").atoms()]
        a = math.radians(at[2] if len(at) > 2 else 0)
        P = []
        for p in fp.kids("pad"):
            if not str(p.atom(0)).isdigit():
                continue
            x, y = [float(v) for v in p.first("at").atoms()[:2]]
            net = p.first("net")
            P.append((at[0] + x * math.cos(a) + y * math.sin(a), at[1] - x * math.sin(a) + y * math.cos(a), str(net.atoms()[-1]) if net else ""))
        if len(P) != 12:
            raise SystemExit("%s %s: %d pads, not 12" % (path, name, len(P)))
        cx, cy = sum(p[0] for p in P) / 12, sum(p[1] for p in P) / 12
        d = min((cx - x0, (-1, 0)), (x1 - cx, (1, 0)), (cy - y0, (0, -1)), (y1 - cy, (0, 1)))[1]       # out of the board, y down
        right = (-d[1], d[0])                                                                      # to one's right when looking out, from above
        out = {}
        for x, y, net in P:
            u, v = (x - cx) * right[0] + (y - cy) * right[1], (x - cx) * d[0] + (y - cy) * d[1]
            out[(round(u / 2.54 + 2.5), 0 if v > 0 else 1)] = net
        if len(out) != 12:
            raise SystemExit("%s %s: the pads are not a 2 x 6 grid" % (path, name))
        return name, out
    raise SystemExit("%s: no such connector (%s)" % (path, ref or "a Pmod plug"))


def kind(net):
    return "ground" if net.upper() in ("GND", "GNDD", "/GND") else "3.3 V" if net.upper() in POWER or net.upper().startswith(("+3V3", "/PMOD_VCC", "VCC_PMOD", "+3.3V")) else "open" if not net or net.startswith("unconnected") else "line"


def meet(plug, socket):
    """[(plug's net, socket's net, fault or "")]: two connectors face each other, so one's left is the other's right."""
    rows = []
    for (col, level), mine in sorted(plug.items(), key=lambda kv: (-kv[0][1], kv[0][0])):
        theirs = socket[(5 - col, level)]
        a, b = kind(mine), kind(theirs)
        rows.append((mine, theirs, "" if a == b or "open" in (a, b) and "line" in (a, b, "line") and "ground" not in (a, b) and "3.3 V" not in (a, b) else "%s meets %s" % (a, b)))
    step = {(int(a[5:]) - int(re.search(r"(\d+)$", b).group(1))) for a, b, bad in rows if re.fullmatch(r"/PMOD\d", a) and re.search(r"PMOD\w*?_?\d+$", b)}
    if len(step) > 1:                                                     # the host may count its lines from 0 or from 1, but in our order
        rows.append(("/PMOD1..8", "the host's lines", "the lines are in another order"))
    return rows


def main():
    import parts
    talk, want = "-v" in sys.argv, [a for a in sys.argv[1:] if not a.startswith("-")]
    stems = want or [b for b in parts.BOARDS if b != "amod_p"]
    expect = {("B", "ECP5-2ADC-2DAC rev B"): True, ("B", "ECP5-2ADC-2DAC rev A"): False, ("B", "Icepi adapter"): True,
              ("A", "ECP5-2ADC-2DAC rev B"): False, ("A", "ECP5-2ADC-2DAC rev A"): True, ("A", "Icepi adapter"): False}
    wrong, seen = 0, 0
    for host, path, refs in HOSTS:
        if not os.path.exists(path):
            print("  not here, not checked: %s (%s)" % (host, os.path.relpath(path, ROOT)))
            continue
        for ref in refs:
            _, socket = connector(path, ref)
            far = behind(path)
            socket = {k: far.get(n, n).split("/")[-1] for k, n in socket.items()}
            for rev, folder in (("B", os.path.join(ROOT, "hardware", "%s.kicad_pcb")), ("A", os.path.join(ROOT, "revA", "%s", "%s.kicad_pcb"))):
                fits, first = [], ""
                for s in stems:
                    p = folder % ((s,) * folder.count("%s"))
                    if not os.path.exists(p):
                        continue
                    rows = meet(connector(p)[1], socket)
                    bad = [r for r in rows if r[2]]
                    fits.append(not bad); seen += 1
                    first = first or (bad and "%s on %s: %s" % (bad[0][0] or "open", bad[0][1] or "open", bad[0][2])) or ""
                    if talk:
                        print("  %s rev %s in %s %s" % (s, rev, host, ref))
                        for mine, theirs, fault in rows:
                            print("      %-12s %-22s %s" % (mine or "(open)", theirs or "(open)", fault))
                ok = all(fits) if expect[(rev, host)] else not any(fits)
                wrong += not ok
                print("  %-4s rev %s tile boards in %s %s: %d of %d fit%s" % ("ok" if ok else "FAIL", rev, host, ref, sum(fits), len(fits), "; " + first if first else ""))
    print("MATING %s: %d pairs" % ("AS THE README SAYS" if not wrong and seen else "NOT AS THE README SAYS", seen))
    return 1 if wrong or not seen else 0


if __name__ == "__main__":
    sys.exit(main())
