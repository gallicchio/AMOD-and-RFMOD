#!/usr/bin/env python3
"""Every supply, reference and ground pin of every chip against its data sheet, and every differential or Pmod line to the pin it is for.

    python3 scripts/check_pins.py [board ...]        exit 1 on a failure that KNOWN does not explain

The engine and its table format: scripts/pin_audit/pin_audit.py (from ai-pcb-design).  The tables: scripts/pin_audit/<board>.py, each limit with
the data sheet's line.  The rails there are worst cases, from 4.75 V at the USB-C to 5.25 V.  It reads out/<board>.net, which the sch stage writes.

Then a check of our own: every op amp's and comparator's input needs a way for direct current (a resistor, a coil, or a chip's output) to a
defined voltage.  AMOD-A's microphone amplifier had only a capacitor on its input in rev A, and none of the other checks could see it.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOARDS = ["amod_p", "amod_n", "amod_a", "amod_c", "amod_m", "amod_b", "rf_mod", "phmod", "iq_mod"]

_SUPPLY = "the board asks for a 5.1 V, 3 A supply, which gives this pin 5.0 V; only a USB port at its 4.75 V minimum is too low (REVB.md 1.11)"
KNOWN = {      # (board, part, pin): why the board ships with it
    ("amod_a", "U901", "14"): "the MC1496's 2.7 V rule becomes 2.4 V with USB at 4.75 V and every tile on: a little less conversion gain, and it still mixes",
    ("iq_mod", "U101", "18"): _SUPPLY, ("iq_mod", "U101", "24"): _SUPPLY,
    ("iq_mod", "U201", "6"): _SUPPLY, ("iq_mod", "U201", "13"): _SUPPLY, ("iq_mod", "U201", "24"): _SUPPLY,
    ("iq_mod", "U702", "3"): _SUPPLY,
}
AMPS = re.compile(r"^(OPA|LMH6629|THS3095|TLV9061|TLV3501|TLV3201|INA128|TCA0372)")
INPUT = re.compile(r"^(\+IN|-IN|IN\+|IN-|\+_|-_|\+$|-$|IN_[+-])")
OPEN_INPUT = {      # (board, net): why nothing holds it
    ("amod_a", "/a10_X"): "the range resistor chosen on the DIP switch, and the device under test, hold it",
    ("amod_a", "/a6_NODE"): "a one-pin converter: the input through 10 k and the FPGA's own feedback bit through 10 k hold it",
    ("amod_c", "/c7_HB"): "c7's hold capacitor: floating is the experiment",
    ("amod_m", "/m11_INP"): "the load cell in its connector holds it", ("amod_m", "/m11_INM"): "the load cell in its connector holds it",
}
RAIL = re.compile(r"^(GND|[+-]\d)|_VS$|VMOT|VMB|V33$|_V3$|PMOD_VCC|AVDD")
OUTPUT = re.compile(r"OUT|^VO|^Y|^Q|VREF|IPROPI|^SO[ABC]|^$")


def netlist(board):
    s = open(os.path.join(ROOT, "out", board + ".net")).read()
    val = dict(re.findall(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)', s))
    nets = {}
    for m in re.finditer(r'\(net\s*\(code "[^"]*"\)\s*\(name "([^"]*)"\)(.*?)(?=\(net\s*\(code|\Z)', s, re.S):
        nets[m.group(1)] = re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)(?:\s*\(pinfunction "([^"]*)"\))?', m.group(2))
    if not val or not nets:
        raise SystemExit("check_pins: nothing read from out/%s.net" % board)
    return val, nets


def floating(board):
    """The amplifier inputs with no direct-current way to a rail or a chip's output: [(ref, value, pin, net)], and how many were looked at."""
    val, nets = netlist(board)
    at = {}
    for n, l in nets.items():
        for ref, pin, fn in l:
            at.setdefault(ref, []).append((pin, fn, n))

    def held(n0):
        seen, todo = {n0}, [n0]
        while todo:
            n = todo.pop()
            if RAIL.search(n):
                return True
            for ref, pin, fn in nets[n]:
                if ref[0] == "U" and OUTPUT.search(re.sub(r"_?\d+$", "", fn)):
                    return True
                if ref[0] == "J" and n == n0 and not re.match(r"SMA", val.get(ref, "")):
                    continue
                if re.match(r"(R|L|FB|F|D|Q)\d", ref):
                    for _, _, m in at[ref]:
                        if m not in seen:
                            seen.add(m); todo.append(m)
        return False
    bad, count = [], 0
    for ref, pins in sorted(at.items()):
        if ref[0] == "U" and AMPS.match(val.get(ref, "")):
            for pin, fn, n in pins:
                if INPUT.match(fn):
                    count += 1
                    if not held(n):
                        bad.append((ref, val[ref], pin, n))
    return bad, count


def main(argv):
    bad = 0
    for b in argv or BOARDS:
        r = subprocess.run([sys.executable, os.path.join(HERE, "pin_audit", "pin_audit.py"), os.path.join(HERE, "pin_audit", b + ".py"), "-v"],
                           capture_output=True, text=True, cwd=ROOT)
        rows = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        done = re.search(r"power pins by voltage, as built: (\d+) rows", r.stdout)
        lines = re.search(r"pair polarity, as built: (\d+) rows", r.stdout)
        if not done or not lines:
            print("  FAIL %s: the audit did not run: %s" % (b, (r.stderr or r.stdout).strip()[-300:])); bad += 1; continue
        seen = set()
        for l in rows:
            f = l.split()
            key = (b, f[1], f[3] if len(f) > 3 else "")
            if key in KNOWN:
                seen.add(key)
            else:
                print("  " + l[:260]); bad += 1
        for key in KNOWN:
            if key[0] == b and key not in seen:
                print("  FAIL %s %s pin %s is in KNOWN but no longer fails: take it out" % key); bad += 1
        loose, count = floating(b)
        for ref, value, pin, n in loose:
            if (b, n) not in OPEN_INPUT:
                print("  FAIL %s %s (%s) pin %s: nothing holds %s at a direct voltage" % (b, ref, value, pin, n)); bad += 1
        print("  %-7s %3s supply pins and %2s lines read, %2d amplifier inputs; %d known low-supply rows" % (b, done.group(1), lines.group(1), count, len(seen)))
    print("PINS " + ("FAILED: %d" % bad if bad else "PASSED"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
