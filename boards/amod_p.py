"""AMOD-P: the passive board.  Sixteen cells, thirteen tiles (PLAN.md section 4), 27 SMA jacks,
two layers.  Every tile here is a ladder (scripts/tiles.ladder) or a hand-laid circuit using the
same Tile model; the responses the silkscreen and the handbook quote come from sim/passive.py.

Rev A was measured on 2026-11-18 (one board on ECP5-2ADC-2DAC, 50 ohm both ends; one on an Icepi Zero, high impedance):
the models below carry what was read, and each tile that read differently from its rev A document says so.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "sim"))
import tiles as T
from tiles import Tile, ladder, LINE_Y, PAD, unit
import passive as P
import geometry as G

STEM = "amod_p"
LAYERS = 2


def rot(dx, dy, r):
    """A footprint-local offset turned by KiCad's rotation r (degrees CCW on a y-down board)."""
    return {0: (dx, dy), 90: (dy, -dx), 180: (-dx, -dy), 270: (-dy, dx)}[r % 360]


def dip_pads(n, x, y, r):
    """Pad centres of our DSHP0n footprint placed at (x, y, r): {pad: (x, y)}.  At rot 0 the pins run along x at
    1.27 mm, pads 1..n along the +y row (pin 1 left), 2n..n+1 along the -y row; way k = pads k and 2n+1-k, one above
    the other.  Rot 90 turns the rows into columns: pins 1..n up the +x column (pin 1 at the bottom); rot 270: pins
    1..n down the -x column (pin 1 at the top), 2n..n+1 down the +x column."""
    out = {}
    for k in range(1, n + 1):
        dx = (k - (n + 1) / 2.0) * 1.27
        for num, dy in ((k, 3.81), (2 * n + 1 - k, -3.81)):
            ox, oy = rot(dx, dy, r)
            out[str(num)] = (x + ox, y + oy)
    return out


def pad2(pkg, x, y, r, pad):
    """Centre of pad 1 or 2 of a two-terminal part at (x, y, r): rot 0 pad 1 at -x, rot 270 pad 1 at -y (top)."""
    d = PAD[pkg] * (-1 if pad == "1" else 1)
    ox, oy = rot(d, 0, r)
    return (x + ox, y + oy)


def tile_p1():
    t = Tile("p1", "pi pad", [(0, 0)], subtitle="-20 dB", sections=["On the air", "The modem against noise"])
    ladder(t, [("shunt", [("R0805", 61.9)]), ("series", "R0805", 249), ("shunt", [("R0805", 61.9)])], out_slot="BR")
    t.result = "-20 dB flat, 50 ohm both ways"
    t.notes = ["A pi attenuator: 61.9 / 249 / 61.9 ohm is -20.0 dB and 50.0 ohm in a 50 ohm system (the tutorial's $10 SMA pad, on the board).",
               "Into a high-impedance load it is only -14 dB: the pad assumes 50 ohm on both sides."]
    return t


def tile_p2():
    t = Tile("p2", "RC low-pass", [(1, 0)], subtitle="159 kHz", sections=["RC and LC circuits", "Feedback control of an RC plant", "Control at the speed of the cable"])
    ladder(t, [("series", "R0805", 1000), ("shunt", [("C0805", 1e-9)])], hiz_out=True, fspan=(1e3, 1e8), out_slot="BR", in_silk="IN 1K")
    t.result = "-3 dB at 159 kHz, then -20 dB/decade; OUT into the ADC's high impedance"
    t.notes = ["1 k and 1 nF: f = 1 / (2 pi R C) = 159 kHz.  Measure OUT with the ADC on its high-impedance setting: a 50 ohm",
               "load would make a 1 k / 50 divider of it.  The lag plant of the tutorial's feedback-control pages; the step response is 1 - exp(-t / 1 us)."]
    return t


def tile_p3():
    t = Tile("p3", "RC high-pass", [(2, 0)], subtitle="159 kHz", sections=["RC and LC circuits"])
    ladder(t, [("series", "C0805", 1e-9), ("shunt", [("R0805", 1000)])], hiz_out=True, fspan=(1e3, 1e8), out_slot="BR", in_silk="IN 1K")
    t.result = "-3 dB at 159 kHz, +20 dB/decade below; OUT into high impedance"
    t.notes = ["The mirror image of p2: the same 1 k and 1 nF the other way round.  A step in gives a spike that decays in 1 us.",
               "Measure OUT with the ADC on its high-impedance setting, as p2."]
    return t


def tile_p4():
    """Series RLC between the jacks: 100 uH and 220 pF, with 47 pF and 100 pF switched in parallel with the capacitor by a
    2-way DIP.  The line runs 0.65 mm high so the 1210 clears both jacks; the switch lies across the top-right quarter
    the OUT jack left (its ways as columns), its left column on the L-C node through the gap between the two parts, its
    right column to the two capacitors standing under it, whose other ends are on the OUT line.  The number, the
    sections and the IN loop take the bottom-left; no OUT loop (the switch has its corner: OUT is the jack)."""
    t = Tile("p4", "series RLC", [(3, 0)], subtitle="100uH 220pF", sections=["RC and LC circuits", "Control at the speed of the cable"])
    LY = 9.95
    ladder(t, [("series", "L1210", 100e-6), ("series", "C0805", 220e-12)], fspan=(1e5, 1e7), xs=[9.0, 13.2], loops=False,
           labels={0: None, 1: None}, out_slot="BR", line_y=LY, legend=False, esr=22.0)
    # the switch at rot 90: pads 4 / 3 down its left column (x 10.49), 1 / 2 down its right column (x 18.11)
    sw = t.add("SW", "DIP2", "DIP2", 14.3, 4.0, 90, {"3": "N1", "4": "N1", "1": "S1", "2": "S2"}, hide_value=True)
    pads = dip_pads(2, 14.3, 4.0, 90)
    xn = 11.39                                                  # between the coil's pad 2 (11.025) and the capacitor's pad 1 (11.75)
    t.wire("N1", [(xn, LY), (xn, pads["4"][1]), pads["4"], pads["3"]], width=0.25)
    cu = t.add("C", "C0603 100pF", "100p", 16.3, 8.2, 270, {"1": "S2", "2": "OUT"}, label=None)      # pad 1 up
    cl = t.add("C", "C0603 47pF", "47p", 17.95, 8.2, 270, {"1": "S1", "2": "OUT"}, label=None)
    t.wire("OUT", [(15.25, LY), (17.95, LY), (cl, "2")])
    t.wire("OUT", [(16.3, LY), (cu, "2")])
    t.wire("S2", [pads["2"], (16.3, pads["2"][1]), (cu, "1")], width=0.25)
    t.wire("S1", [pads["1"], (pads["1"][0], 6.6), (17.95, 6.6), (cl, "1")], width=0.25)
    tp = t.loop("IN", 6.6, 14.2, 0, "IN", label_at="hide")
    t.wire("IN", [(4.75, LY), (4.75, 14.2), (tp, "1")])
    t.text(2.3, 12.0, t.id, 1.5, 0.3, "center")
    t.text(1.2, 17.2, T.label_case(t.name), 0.8, 0.15, "left")
    t.text(1.2, 18.7, t.subtitle, 0.8, 0.15, "left")
    # the responses for the four switch states.  The coil's loss is 22 ohm at 1 MHz (its own Q 30, as TDK's curves for the
    # NLV32T-101J have it), read on rev A at all four settings: 1.075, 0.975, 0.875 and 0.825 MHz, the peak -1.8 dB, Q 5.4
    # with the switches off.  Rev A's documents took the 10 ohm DC resistance (Q 60).
    RL = 22.0
    f = P.logspace(1e5, 1e7, 1200)
    res = {}
    for name, cadd in (("off", 0), ("1", 47e-12), ("2", 100e-12), ("1+2", 147e-12)):
        g = P.db(P.response([("series", P.series_arm(P.L(100e-6, RL), P.C(220e-12 + cadd)))], f))
        res[name] = P.peak(f, g)
    t.sim["peaks"] = {k: v[0] for k, v in res.items()}
    t.plot = dict(kind="bode", x=f, y=P.db(P.response([("series", P.series_arm(P.L(100e-6, RL), P.C(220e-12)))], f)))
    t.result = "a peak at %.2f MHz (switches off), %.2f with 1, %.2f with 2, %.2f with both; Q 5.4 (measured on rev A)" % (
        res["off"][0] / 1e6, res["1"][0] / 1e6, res["2"][0] / 1e6, res["1+2"][0] / 1e6)
    t.notes = ["Series L C between 50 ohm ports: a band-pass at f = 1 / (2 pi sqrt(L C)) whose Q = sqrt(L/C) / (100 + R_coil) is 5.4",
               "(measured; the coil by itself has Q 30: 22 ohm at 1 MHz, twice its DC resistance).  The DIP switch adds 47 pF (way 1) and 100 pF (way 2) across the 220 pF to move",
               "the peak; a resonant plant for feedback control, a lockbox's cavity before the real one.  No OUT loop (the switch took its corner)."]
    t.sch_draw = draw_p4
    return t


def draw_p4(ctx, t):
    T.draw_ladder(ctx, t)
    ctx.note(t, ["the DIP switch and its two capacitors are drawn on the right: way 1 adds 47 pF, way 2 adds 100 pF across C",
                 "(each way from the L-C node to the OUT node through its capacitor)"])
    ctx.dip_caps(t)


def tile_p5():
    t = Tile("p5", "LC low-pass", [(0, 1)], subtitle="9 MHz", sections=["Fast captures", "Chirps, Zadoff-Chu and LoRa", "RC and LC circuits"])
    ladder(t, [("shunt", [("C0805", 220e-12)]), ("series", "L0805", 1.5e-6), ("shunt", [("C0805", 680e-12)]),
               ("series", "L0805", 1.5e-6), ("shunt", [("C0805", 220e-12)])], fspan=(1e5, 1e8), out_slot="BR",
           labels={2: (-1.13, 0, "right", 0.8)},                  # the middle capacitor's value on its left, off the OUT jack
           esr=3.0)                                               # the 1.5 uH coils at 9 MHz: Q 28, measured on rev A
    t.result = "-3 dB at %.1f MHz, -30 dB at 18 MHz: the anti-alias filter in front of a 25 MS/s ADC" % (t.sim["f3"] / 1e6)
    t.notes = ["5th-order Butterworth, 50 ohm: 220 pF, 1.5 uH, 680 pF, 1.5 uH, 220 pF (the exact values are 219 pF, 1.43 uH, 707 pF).",
               "Before the ADC it removes the alias (the ghost image above Nyquist); after the DAC it smooths the steps."]
    return t


def tile_p6():
    t = Tile("p6", "LC low-pass", [(1, 1)], subtitle="115 kHz", sections=["Trading speed for bits", "RC and LC circuits"])
    ladder(t, [("shunt", [("C0805", 10e-9), ("C0805", 10e-9)]), ("series", "L1210", 150e-6), ("shunt", [("C0805", 10e-9), ("C0805", 10e-9)])],
           fspan=(1e3, 1e7), labels={1: None, 2: (0.6, -2.3, "center", 0.8), 3: None}, out_slot="BR", line_y=9.95,   # the inner pair unlabelled
           loop_at={"IN": (8.9, 14.6, 90, [(7.4, 9.95), (7.4, 13.0), (8.9, 13.0)])},       # the line up 0.65: the 1210 clears both jacks
           esr=6.1)                                               # the NLCV32T-151K's own resistance
    # a third 10 nF on each side would make 30 nF (the design value for 3rd-order Butterworth at 106 kHz with 150 uH);
    # with 20 nF the model gives 113 kHz and rev A read 115 kHz (its documents said 118: a coil without resistance)
    assert 110e3 < t.sim["f3"] < 120e3, t.sim["f3"]
    t.result = "-3 dB at 115 kHz (measured on rev A), -0.5 dB at DC: the reconstruction filter after a one-bit DAC"
    t.notes = ["3rd-order pi, 50 ohm: 2 x 10 nF, 150 uH, 2 x 10 nF, all C0G (JLCPCB stocks no 22 nF C0G in 0805 or 1206).",
               "The coil's 6.1 ohm costs 0.5 dB at DC.",
               "Turns a one-bit (delta-sigma) DAC stream into a tone; a slow plant for feedback control, with p2."]
    return t


def tile_p7():
    """The band-pass, laid by hand as an S (the same turned half a turn): IN straight down through a capacitor into the
    bottom-left quarter and a series coil there, up the middle past the shunt tank, a series coil in the top-right quarter
    and a capacitor straight down into OUT.  The tank lies between the jacks, its coil under IN and its capacitor over OUT.

    Rev A had five 0603 parts in one row and lost 5 to 7 dB in its pass band (-5.4 dB on one host, -6.8 on the other): the
    tank's 330 nH had 3 ohm of wire (Q 4 at 6 MHz), and the 2.7 uH multilayers, rated 15 mA, read 3.3 to 3.8 uH with 10
    ohm and more of loss at the tile's 20 mA.  Now all three coils are 1210 wire-wounds: see sim/p7_loss.py."""
    import p7_loss
    t = Tile("p7", "band-pass", [(2, 1)], subtitle="4.7-7.5 MHz", sections=["Chirps, Zadoff-Chu and LoRa", "A radio link", "On the air"])
    jin = t.jack("TL", "IN", "IN", "in", "±4 V")
    jout = t.jack("BR", "OUT", "OUT", "out", "")
    c1 = t.add("C", "C0603 270pF", "270pF", 4.75, 13.0, 270, {"1": "IN", "2": "N1"}, label=(-0.45, 2.0, "right", 0.8))
    l1 = t.add("L", "L1210 2.7uH", "2.7uH", 7.8, 15.0, 0, {"1": "N1", "2": "N2"}, label=(1.4, 2.5, "center", 0.8))
    lt = t.add("L", "L1210 330nH", "330nH", 8.9, 9.95, 180, {"1": "N2", "2": "GND"}, label=(1.8, 2.5, "right", 0.8))    # pad 1 at +x
    ct = t.add("C", "C0603 2.2nF", "2.2nF", 13.1, 10.6, 0, {"1": "N2", "2": "GND"}, label=None)
    l2 = t.add("L", "L1210 2.7uH", "2.7uH", 12.2, 5.0, 0, {"1": "N2", "2": "N3"}, label=(0.7, -2.1, "center", 0.8))
    c2 = t.add("C", "C0603 270pF", "270pF", 15.25, 7.0, 270, {"1": "N3", "2": "OUT"}, label=(0.45, -2.0, "left", 0.8))
    xm = 11.1                                                       # the middle node's column, 0.33 left of OUT's legs
    t.wire("IN", [(jin, "1"), (c1, "1")])
    t.wire("N1", [(c1, "2"), (4.75, 15.0), (l1, "1")])
    t.wire("N2", [(l1, "2"), (xm, 15.0), (xm, 5.0), (l2, "1")])
    t.wire("N2", [(lt, "1"), (xm, 9.95)])
    t.wire("N2", [(xm, 10.6), (ct, "1")])
    t.wire("N3", [(l2, "2"), (15.25, 5.0), (c2, "1")])
    t.wire("OUT", [(c2, "2"), (jout, "1")])
    t.gnd_stub(lt, "2", (6.1, 9.95), sym=(0, 1))
    t.gnd_stub(ct, "2", (13.875, 9.4))
    a = t.loop("IN", 2.5, 10.0, 0, "IN", label_at="hide")
    t.wire("IN", [(4.75, 10.0), (a, "1")])
    b = t.loop("OUT", 17.5, 10.0, 0, "OUT", label_at="hide")
    t.wire("OUT", [(15.25, 10.0), (b, "1")])
    t.text(9.7, 1.9, t.id, 1.5, 0.3, "center")
    t.text(19.2, 1.5, T.label_case(t.name), 0.8, 0.15, "right")
    t.text(1.2, 18.9, t.subtitle, 0.8, 0.15, "left")
    # the response with the coils' real loss at 6 MHz: Q 36 for the TDK's 2.7 uH, 0.58 ohm for the ceramic-cored 330 nH
    f = P.logspace(1e6, 3e7, 600)
    g = p7_loss.response(f, 2.7e-6, p7_loss.esr(2.7e-6, 36), 330e-9, 0.58)
    t.sim.update(f=f.tolist(), db=g.tolist(), peak=P.peak(f, g))
    t.plot = dict(kind="bode", x=f, y=g)
    t.back_plot = dict(x=f.tolist(), y=g.tolist(), xlog=True, xlim=(1e6, 3e7), ylim=(-60.0, 0.0), xt=("1M", "30M"), yt=("0", "-60 dB"), name="")
    fpk, gpk = t.sim["peak"]
    t.text(1.2, 17.5, "%.1f dB" % gpk, 0.8, 0.15, "left")
    # the ladder's drawing for the schematic: its elements in order, and which part is which
    t.elements = [("series", "C0603", 270e-12), ("series", "L1210", 2.7e-6), ("shunt", [("L1210", 330e-9), ("C0603", 2.2e-9)]),
                  ("series", "L1210", 2.7e-6), ("series", "C0603", 270e-12)]
    t.series_refs, t.shunt_refs = [c1, l1, l2, c2], [lt, ct]
    t.sch_draw = T.draw_ladder
    t.result = "the digital-communications pages' band (a 6.25 MHz carrier): %.1f dB at %.1f MHz, 3 dB down from there at %.1f and %.1f MHz" % (gpk, fpk / 1e6, *band(t.sim))
    t.notes = ["3rd-order Butterworth band-pass, 6.05 MHz centre, 3.1 MHz wide: series 270 pF + 2.7 uH, shunt 330 nH || 2.2 nF, series 2.7 uH + 270 pF",
               "(the exact values: 269 pF, 2.57 uH, 337 nH, 2.05 nF).  The coils' loss is the filter's: Q 36 (2.7 uH) and 21 (330 nH) at 6 MHz",
               "cost %.1f dB in the band (rev A's small coils cost 5 to 7).  The tutorial's filtered chips in copper; it cleans a transmitter's" % -gpk,
               "harmonics and is a radio link's receiver front end."]
    return t


def band(sim, down=3.0):
    import numpy as np
    f, g = np.array(sim["f"]), np.array(sim["db"])
    pk = g.max()
    sel = f[g > pk - down]
    return sel.min() / 1e6, sel.max() / 1e6


def tile_p8():
    """A 4 MHz crystal in series between the jacks: the sharpest resonance on the board.  An HC-49S is 11.5 mm long, more
    than either quarter of a cell the jacks leave, so it lies at 45 degrees across the cell, from the bottom-left to the
    top-right, and the two jacks sit 0.5 mm further out along the other diagonal (TLo, BRo) so its courtyard clears
    theirs.  Each jack's stub runs straight to the crystal's near pad; the loops stand on the stubs, the number in the
    top-right corner, the name in the bottom-left, the sections in the gutter above."""
    t = Tile("p8", "quartz crystal", [(3, 1)], subtitle="4 MHz", sections=["The Q of a quartz crystal", "Your crystal against a reference", "More ideas for one board"])
    jin = t.jack("TLo", "IN", "IN", "in", "±0.6 V")
    jout = t.jack("BRo", "OUT", "OUT", "out", "")
    y1 = t.add("Y", "XTAL4M", "4 MHz", 10.0, 10.0, 45, {"1": "IN", "2": "OUT"}, label=None)   # pad 1 at (6.78, 13.22), pad 2 at (13.22, 6.78)
    t.wire("IN", [(jin, "1"), (4.25, 13.22), (y1, "1")])
    t.wire("OUT", [(y1, "2"), (15.75, 6.78), (jout, "1")])
    a = t.loop("IN", 2.0, 10.2, 90, "IN", label_at="hide")
    t.wire("IN", [(4.25, 10.2), (a, "1")])
    b = t.loop("OUT", 18.0, 9.8, 90, "OUT", label_at="hide")
    t.wire("OUT", [(15.75, 9.8), (b, "1")])
    t.text(17.4, 2.0, t.id, 1.5, 0.3, "center")
    t.text(17.4, 3.75, t.subtitle, 0.8, 0.15, "center")
    t.text(1.2, 17.2, "Quartz", 0.8, 0.15, "left")
    t.text(1.2, 18.7, "crystal", 0.8, 0.15, "left")
    import numpy as np
    # read on rev A: f_s 3,999,585 Hz, -3 dB 65 Hz wide between 50 ohm ports, R_m 52 ohm, C_m 4.3 fF, Q 180,000 (one crystal);
    # the notch 4.6 kHz above f_s on the other, so C_0 is 1.87 pF.  Rev A's documents guessed 15 fF, Q 50,000 and 4 pF.
    fx = np.linspace(3.994e6, 4.006e6, 24001)
    g = P.db(P.response([("series", P.crystal(4.0e6, 4.3e-15, 180000, 1.87e-12))], fx))
    fp, gp = P.peak(fx, g)
    fn = float(fx[int(np.argmin(g))])
    t.sim["crystal"] = dict(f_s=fp, db=gp, f_p=fn)
    t.plot = dict(kind="bode", x=fx, y=g)
    t.result = "a pass 65 Hz wide at the series resonance near 4.000 MHz (%.1f dB) and a notch %.1f kHz above it, the parallel resonance" % (gp, (fn - fp) / 1e3)
    t.notes = ["The crystal in series between 50 ohm ports: it passes at its series resonance f_s (R_m about 52 ohm: %.1f dB) and blocks at" % gp,
               "the parallel resonance f_p = f_s (1 + C_m / 2 C_0) a few kHz above.  A capacitor across OUT (a tee at the ADC) pulls f_p",
               "down toward f_s and leaves f_s alone: the pulling the tutorial measures against a reference.  Measured on rev A: C_m 4.3 fF, Q 180 000, R_m 52 ohm.",
               "The maker allows 500 uW in the crystal: a source of 0.6 V peak (open circuit) at f_s."]
    t.sch_draw = lambda ctx, tt: ctx.generic_series(tt)
    return t


def tile_p9():
    """A "455 kHz" ceramic resonator (it passes at 437 and blocks at 460) in series between the jacks, at 45 degrees across the cell (bottom-left to top-right)
    between the IN jack (top-left) and the OUT jack (bottom-right); each stub runs to the resonator's near lead."""
    t = Tile("p9", "ceramic res.", [(0, 2)], subtitle="455 kHz", sections=["RC and LC circuits", "The Q of a quartz crystal"])
    jin = t.jack("TL", "IN", "IN", "in", "±4 V")
    jout = t.jack("BR", "OUT", "OUT", "out", "")
    y1 = t.add("Y", "RES455", "455 kHz", 10.0, 10.0, 45, {"1": "IN", "2": "OUT"}, label=None)   # pad 1 at (8.23, 11.77), pad 2 at (11.77, 8.23)
    t.wire("IN", [(jin, "1"), (4.75, 11.77), (y1, "1")])
    t.wire("OUT", [(y1, "2"), (15.25, 8.23), (jout, "1")])
    a = t.loop("IN", 4.0, 14.6, 0, "IN", label_at="hide")
    t.wire("IN", [(4.75, 11.77), (4.75, 14.6), (a, "1")])
    b = t.loop("OUT", 15.25, 4.6, 90, "OUT", label_at="hide")
    t.wire("OUT", [(15.25, 8.23), (b, "1")])
    t.text(11.5, 2.2, t.id, 1.5, 0.3, "center")
    t.text(1.2, 17.2, T.label_case(t.name), 0.8, 0.15, "left")
    t.text(1.2, 18.7, "pass 437 kHz", 0.8, 0.15, "left")
    import numpy as np
    fx = np.linspace(4.0e5, 5.2e5, 6001)
    # read on rev A, two resonators alike within 0.2 %: C_m 27 pF, L_m 4.9 mH, C_0 257 pF, f_s 437.5 / 436.8 kHz, f_p 459.9 /
    # 459.2 kHz, Q 1200 / 1900.  Rev A's documents guessed C_m 7 pF, Q 400 and a pass at 455 kHz.
    g = P.db(P.response([("series", P.crystal(437.2e3, 27e-12, 1500, 257e-12))], fx))
    fp, gp = P.peak(fx, g)
    t.sim["res"] = (fp, gp, float(fx[int(np.argmin(g))]))
    t.plot = dict(kind="bode", x=fx, y=g)
    t.result = "a pass at %.0f kHz (%.1f dB) and a notch at %.0f kHz: a resonator with a Q of 1200 to 1900, between p4's LC and p8's quartz" % (fp / 1e3, gp, t.sim["res"][2] / 1e3)
    t.notes = ["A two-terminal \"455 kHz\" ceramic resonator in series (JLCPCB stocks no three-terminal 455 kHz filter).  It passes at its series",
               "resonance, 437 kHz, and blocks at its parallel one, 460; an oscillator runs between them, at the 455 it is sold as.",
               "Its Q sits between the LC's and the crystal's.  Measured on rev A: C_m 27 pF, L_m 4.9 mH, C_0 257 pF, Q 1200 to 1900."]
    t.sch_draw = lambda ctx, tt: ctx.generic_series(tt)
    return t


def tile_p10():
    """A 1 k series resistor and two 1N4148W antiparallel to ground: the tutorial's clipper.  The diodes stand up from the OUT line
    into the top-right quarter, either side of the OUT loop's lead, each to its own ground via above it."""
    t = Tile("p10", "clipper", [(3, 3)], subtitle="1N4148 ±0.6 V", sections=["Harmonics: a diode clipper"])
    ladder(t, [("series", "R0805", 1000)], hiz_out=True, xs=[8.0], out_slot="BR", legend=False, in_silk="IN 1K")
    t.text(10.7, 2.1, t.id, 1.2, 0.24, "center")
    t.text(1.2, 17.2, T.label_case(t.name), 0.8, 0.15, "left")
    t.text(1.2, 18.7, t.subtitle, 0.8, 0.15, "left")
    LY = LINE_Y
    d1 = t.add("D", "D1N4148", "1N4148W", 12.0, 8.4, 270, {"1": "GND", "2": "OUT"}, label=None)      # rot 270: pad 1 (K) up, to ground
    d2 = t.add("D", "D1N4148", "1N4148W", 17.2, 8.4, 90, {"1": "OUT", "2": "GND"}, label=None)       # rot 90: pad 1 (K) down, on OUT
    t.wire("OUT", [(12.0, LY), (d1, "2")])
    t.wire("OUT", [(15.25, LY), (17.2, LY), (d2, "1")])
    t.gnd_stub(d1, "1", (12.0, 5.0), sym=(0, -1))
    t.gnd_stub(d2, "2", (17.2, 5.4), sym=(1, 0))
    t.result = "a sine of more than 1 V comes out flat-topped at about ±0.6 V; the ADC on high impedance"
    t.notes = ["1 k in series, then a 1N4148W each way to ground: whatever goes in, OUT stays within a diode drop.  Harmonics: the",
               "clipped sine's spectrum against the amplitude; the 1 k limits the diode current to a few milliamps from a ±4 V source."]
    t.sch_draw = lambda ctx, tt: ctx.generic_series(tt)
    return t


def tile_p11():
    """20 LC sections of 1 uH and 390 pF (50 ohm, 21 ns each): a 420 ns tapped delay line on three cells.  Each section is
    an 0603 inductor on the line and an 0402 capacitor hanging from the node after it, 4.0 mm a section.  The jacks sit
    on the checkerboard: IN at the first cell's top-left, OUT at its bottom-right, the 100 and 200 ns taps at the second
    and third cells' top-left, the 300 ns tap at the third cell's bottom-right.  Row A runs right along the line from IN
    under the top jacks (twelve sections), drops left of the 300 ns jack, and row B runs back along y = 15.25 (eight)
    into OUT; row B's capacitors stand up, between row A's.  Each tap leaves its node through 470 ohm: nodes 5 and 10
    up past row A to a resistor beside their jack, node 15 down under row B and along the bottom edge into its jack
    from below.  (The taps are still called 100, 200 and 300 ns here and in the netlist; the board prints what rev A
    measured, 105, 210 and 315: the coils are 13 % over their 1.0 uH.)"""
    t = Tile("p11", "delay line", [(1, 2), (2, 2), (3, 2)], subtitle="420 ns, a tap every 105", sections=["A quarter-wave stub", "The channel", "Chirps, Zadoff-Chu and LoRa", "Control at the speed of the cable"])
    jin = t.jack("TL", "IN", "IN", "in", "±4 V")
    j1 = t.jack("TL1", "100ns", "T1J", "out", "", silk="105ns")
    j2 = t.jack("TL2", "200ns", "T2J", "out", "", silk="210ns")
    j3 = t.jack("BR2", "300ns", "T3J", "out", "", silk="315ns")
    jout = t.jack("BR0", "OUT", "OUT", "out", "")
    pitch, cap_dx, yA, yB = 4.0, 2.0, LINE_Y, 15.25
    xA0 = 6.5                                 # L1's centre
    nA = 12                                   # sections in row A
    xB0 = xA0 + (nA - 1) * pitch + cap_dx     # L13 under C12, so the two rows' parts line up
    def net(k):
        return {0: "IN", 20: "OUT", 5: "T1", 10: "T2", 15: "T3"}.get(k, "N%d" % k)
    nodes = {0: (4.75, yA)}
    xd = xB0 + 1.5                            # the drop from row A's end to row B's start, left of the 300 ns jack's legs
    start_b = (xd, yB)
    for k in range(1, 21):
        if k <= nA:
            x, y, sgn = xA0 + (k - 1) * pitch, yA, 1
        else:
            x, y, sgn = xB0 - (k - nA - 1) * pitch, yB, -1
        l = t.add("L", "L0603 1uH", "1u", x, y, 0 if sgn > 0 else 180, {"1": net(k - 1), "2": net(k)}, hide_value=True)
        cx = x + cap_dx * sgn
        csg = -1 if (sgn > 0 and 11.0 < cx < 19.5) else sgn      # row A's capacitors over the OUT jack stand up instead
        c = t.add("C", "C0402 390pF", "390p", cx, y + PAD["0402"] * csg, 270 if csg > 0 else 90, {"1": net(k), "2": "GND"}, hide_value=True)
        t.wire(net(k - 1), [start_b if k == nA + 1 else nodes[k - 1], (l, "1")])
        nodes[k] = (cx, y)
        t.wire(net(k), [(l, "2"), (c, "1")])
        t.gnd_stub(c, "2", (cx, y + (2 * PAD["0402"] + 0.8) * csg))
    t.wire("IN", [(jin, "1"), (4.75, yA)])
    t.wire("N%d" % nA, [nodes[nA], (xd, yA), (xd, yB)])
    t.wire("OUT", [nodes[20], (jout, "1")])
    # the taps
    r1 = t.add("R", "R0805 470R", "470", 20.0, 4.75, 0, {"1": "T1", "2": "T1J"}, label=None)
    t.wire("T1", [nodes[5], (nodes[5][0], 9.0), (18.4, 9.0), (18.4, 4.75), (r1, "1")])
    t.wire("T1J", [(r1, "2"), (j1, "1")])
    r2 = t.add("R", "R0805 470R", "470", 41.5, 4.75, 0, {"1": "T2", "2": "T2J"}, label=None)
    t.wire("T2", [nodes[10], (nodes[10][0], 9.0), (39.9, 9.0), (39.9, 4.75), (r2, "1")])
    t.wire("T2J", [(r2, "2"), (j2, "1")])
    r3 = t.add("R", "R0805 470R", "470", 46.0, 17.4, 0, {"1": "T3", "2": "T3J"}, label=None)
    t.wire("T3", [nodes[15], (nodes[15][0], 17.4), (r3, "1")])
    t.wire("T3J", [(r3, "2"), (53.5, 17.4), (53.5, 19.3), (58.25, 19.3), (j3, "1")])
    tp = t.loop("IN", 4.75, 15.5, 90, "IN", label_at=(1.6, 0, "left", 0.8))
    t.wire("IN", [(4.75, yA), (tp, "1")])
    tx = 57.0
    t.text(tx, 2.0, t.id, 1.5, 0.3, "center")
    t.text(tx, 4.0, "Delay line", 0.9, 0.17, "center")
    t.text(tx, 5.6, "an echo", 0.8, 0.15, "center")
    t.text(tx, 6.95, "every 105 ns", 0.8, 0.15, "center")
    t.text(30.5, 17.35, "420 ns, 50 ohm: 20 x 1uH + 390pF", 0.8, 0.15, "center")
    t.text(30.5, 18.7, "21 ns a section, taps via 470 ohm", 0.8, 0.15, "center")
    import numpy as np
    f = P.logspace(1e5, 1e8, 800)
    # read on rev A: 421 ns end to end (396 designed), -0.5 dB at DC, -3 dB at 6.2 MHz.  The fits put L C 13 to 17 % over the
    # parts' marks (the 1 uH multilayers are +-10 %) and the coils' Q at 53 on one board and 24 on the other: 1.13 uH, Q 40.
    L_, Q_, R_, sec = 1.13e-6, 40.0, 0.25, []
    for k in range(20):
        sec += [("series", lambda w: 1j * w * L_ * (1 - 1j / Q_) + R_), ("shunt", P.C(390e-12))]
    g = P.db(P.response(sec, f))
    t.sim.update(f=f.tolist(), db=g.tolist(), f3=P.corner(f, g), delay_ns=421.0, z0=(L_ / 390e-12) ** 0.5)
    assert abs(20 * (L_ * 390e-12) ** 0.5 * 1e9 - 421) < 3 and 5.5e6 < t.sim["f3"] < 7e6, t.sim["f3"]
    t.plot = dict(kind="bode", x=f, y=g)
    t.result = "a pulse arrives at OUT %.0f ns late, at the taps every %.0f ns (measured on rev A); -3 dB at %.1f MHz, and near 15 MHz it disperses" % (t.sim["delay_ns"], t.sim["delay_ns"] / 4, t.sim["f3"] / 1e6)
    t.notes = ["Twenty sections of 1.0 uH and 390 pF, 396 ns and 51 ohm by their marks; rev A read 421 ns, so the coils are 1.13 uH: Z0 = sqrt(L/C) = %.0f ohm," % t.sim["z0"],
               "%.0f ns a section, cut-off 1 / (pi sqrt(LC)) = 15 MHz.  421 ns is 275 ft of RG-58.  Leave OUT open and a pulse comes back the same way up; short it and it comes back inverted;",
               "50 ohm on OUT and nothing comes back (the quarter-wave and reflection experiments).  The taps are a channel's echo and a",
               "radar target on a cable; near 15 MHz the phase velocity falls and a chirp spreads (below that, a pure-delay plant for control).  A tap through 470 ohm: x1 into a",
               "high-impedance scope, /10 into 50 ohm."]
    t.sch_draw = lambda ctx, tt: ctx.delay_line(tt)
    return t


def tile_p12():
    """Four LEDs, each with its own 1 k and its own way of the DIP switch, from one jack: V_f against wavelength is Planck's
    constant.  From IN a bus runs along the top edge; under it stand four columns, a 1 k and a test loop each, down to the
    switch's upper pads; from its lower pads the LEDs' wires run left under the body to the four LEDs in a column at the
    left edge, each to its own ground via.

    Rev A had one 100 ohm before the switch, so with several ways on the red LED held the node at 1.8 V and the others
    stayed dark.  With a resistor each, all four can be on and a rising ramp lights them in order.  The loop is on the
    resistor's side of the switch, so a way that is ON shows its LED's voltage and a way that is OFF shows IN's: the current
    in LED k is (V of an OFF loop - V of loop k) / 1 k, an I-V curve with two probes and no tee."""
    t = Tile("p12", "LEDs", [(0, 3)], subtitle="", sections=["More ideas for one board"])
    jin = t.jack("TL", "IN", "IN", "in", "0-5 V", silk="IN 0-5 V")
    xs, BUS_Y = (9.75, 12.6, 15.45, 18.3), 0.7
    sw = t.add("SW", "DIP4", "DIP4", 14.0, 14.8, 0, {"1": "L1", "2": "L2", "3": "L3", "4": "L4", "8": "N1", "7": "N2", "6": "N3", "5": "N4"}, hide_value=True)
    pads = dip_pads(4, 14.0, 14.8, 0)
    t.wire("IN", [(jin, "1"), (4.75, BUS_Y), (8.7, BUS_Y)], silk=False)        # under the jack's name
    t.wire("IN", [(8.7, BUS_Y), (xs[-1], BUS_Y)])
    for k, x in enumerate(xs, 1):
        r = t.add("R", "R0603 1k", "1k", x, 2.6, 270, {"1": "IN", "2": "N%d" % k}, label=None)          # pad 1 up, on the bus
        t.wire("IN", [(x, BUS_Y), (r, "1")])
        tp = t.loop("N%d" % k, x, 6.45, 90, "V%d" % k, label_at="hide")
        t.wire("N%d" % k, [(r, "2"), (tp, "1")])
        px, py = pads[str(9 - k)]
        yj = 9.75 if k in (1, 4) else 9.2                               # the outer two jog lower, clear of the inner two's corners
        t.wire("N%d" % k, [(tp, "1"), (x, yj), (px, yj), (px, py)])
    for k, (key, name) in enumerate((("LED_R", "red"), ("LED_Y", "yellow"), ("LED_G", "green"), ("LED_B", "blue")), 1):
        px, py = pads[str(k)]
        ry = py if k == 1 else py - 1.95 * (k - 1)
        d = t.add("LED", key, name, 4.2, ry, 0, {"1": "GND", "2": "L%d" % k}, label=None)   # rot 0: pad 1 (K) at -x, pad 2 (A) at +x
        t.wire("L%d" % k, [(px, py), (d, "2")] if k == 1 else [(px, py), (px, ry), (d, "2")])
        t.gnd_stub(d, "1", (1.9, ry), sym=(-1, 0))
    t.text(3.0, 10.1, t.id, 1.5, 0.3, "center")
    t.text(5.9, 9.8, "LEDs", 0.9, 0.17, "left")
    t.text(6.1, 11.3, "1k each", 0.8, 0.15, "left")
    t.text(18.8, 14.8, "all 4 need 3 V", 0.8, 0.15, "center", 90)
    t.result = "a slow ramp on IN lights red, yellow, green and blue in order; the voltage where each starts to glow against 1/wavelength is h/e"
    t.notes = ["1 k to each LED and a way of the switch for each, so all four can be on together.  A loop shows its LED's voltage while its way is on,",
               "and IN's while it is off: the LED's current is the difference / 1 k.  The knee voltage of each colour against c / lambda gives",
               "Planck's constant.  IN needs 3 V for all four: a DAC of 2 V open circuit lights only 1 and 2 (green's photon takes 2.36 eV, blue's 2.64).",
               "Way 1 red 630 nm (AlGaInP), 2 yellow 596 (AlGaInP), 3 green 525 (InGaN), 4 blue 469 nm (InGaN): the InGaN pair lie",
               "above the line.  At 3.9 V about 2 mA in red and yellow, 1 mA in green and blue.  The colours are not on the silk: light them."]
    t.sch_draw = lambda ctx, tt: ctx.netlist_block(tt)
    return t


def tile_p13():
    """An AM loopstick: a 3-way terminal for the ferrite rod's coil (ends and tap), 47 / 100 / 220 / 470 pF across it on a
    4-way DIP, a 2-way terminal beside it for an external tuning capacitor (VAR C, in parallel with the switched ones), the
    jack on the tap; the rod lies along the board's bottom edge under two pairs of cable-tie slots.  Both terminals take
    their wires from the bottom edge, and their pins are named in the margin below them.  The DIP and its capacitors fill
    the right cell's top half: each capacitor's wire leaves its switch pad and turns up or down to its row (the top pad's
    wire outermost, so none cross)."""
    t = Tile("p13", "AM loopstick", [(1, 3), (2, 3)], subtitle="0.5-1.7 MHz", sections=["An AM radio"])
    idx = t.idx
    jack = t.jack("TL", "OUT", "TAP", "out", "to a4")
    j = t.add("J", "TERM3", "coil", 10.5, 15.2, 180, {"1": "HOT", "2": "TAP", "3": "GND"}, hide_value=True)     # wires enter from the bottom edge
    jv = t.add("J", "TERM2", "VAR C", 28.0, 15.2, 180, {"1": "HOT", "2": "GND"}, hide_value=True)              # pad 1 at x 30.5, pad 2 at 25.5
    sw = t.add("SW", "DIP4", "DIP4", 25.0, 5.4, 270, {"1": "HOT", "2": "HOT", "3": "HOT", "4": "HOT", "5": "C4", "6": "C3", "7": "C2", "8": "C1"}, hide_value=True)
    pads = dip_pads(4, 25.0, 5.4, 270)
    t.wire("HOT", [(j, "1"), (19.3, 15.2), (19.3, 10.8), (30.5, 10.8), (jv, "1")])
    t.wire("HOT", [(19.3, 10.8), (19.3, pads["1"][1]), pads["1"], pads["4"]])
    rows = (1.6, 3.8, 6.035, 8.2)
    xj = (30.0, 30.6, None, 30.0)                      # the turns: C1 up and C4 down at 30.0, C2 up at 30.6, C3 straight across
    for k, (val, key) in enumerate((("47p", "C0805 47pF"), ("100p", "C0805 100pF"), ("220p", "C0805 220pF"), ("470p", "C0805 470pF")), 1):
        px, py = pads[str(9 - k)]
        ry = rows[k - 1]
        c = t.add("C", key, val, 32.9, ry, 0, {"1": "C%d" % k, "2": "GND"}, label=None)
        if xj[k - 1] is None:
            t.wire("C%d" % k, [(px, py), (c, "1")])
        else:
            t.wire("C%d" % k, [(px, py), (xj[k - 1], py), (xj[k - 1], ry), (c, "1")])
        t.gnd_stub(c, "2", [(34.9, ry), (34.9, 9.8)], sym=(1, 0))
        t.text(35.7, ry, "%d: %s" % (k, val), 0.8, 0.15, "left")
    t.gnd_stub(j, "3", (1.7, 15.2), sym=(0, -1))
    t.gnd_stub(jv, "2", (23.3, 15.2), sym=(0, 0))      # under the terminal's body, beside its pad
    t.wire("TAP", [(j, "2"), (10.5, 10.2), (4.75, 10.2), (jack, "1")])
    a = t.loop("TAP", 14.0, 7.7, 0, "TAP", label_at=(2.4, 0, "left", 0.8))
    t.wire("TAP", [(10.5, 10.2), (14.0, 10.2), (a, "1")])
    b = t.loop("HOT", 37.0, 12.4, 0, "HOT")
    t.wire("HOT", [(30.5, 10.8), (33.9, 10.8), (33.9, 12.4), (b, "1")])
    for x, s in ((5.5, "GND"), (10.5, "TAP"), (15.5, "HOT"), (25.5, "GND"), (30.5, "HOT")):
        t.text(x, 20.8, s, 0.8, 0.15, "center")                    # in the margin below, where the wires come in
    t.text(11.5, T.ID_Y, t.id, 1.5, 0.3, "center")
    t.titles.append("AM loopstick")
    t.info(["VAR C", "optional"], near=(35.0, 15.8))
    t.info(["0.5-1.7 MHz"], near=(41.0, 18.6), justify="right")
    import numpy as np
    L = 330e-6
    t.sim["f_res"] = {k: 1 / (2 * np.pi * np.sqrt(L * c)) for k, c in (("1", 47e-12), ("2", 100e-12), ("3", 220e-12), ("4", 470e-12), ("3+4", 690e-12), ("all", 837e-12))}
    t.result = "with a 330 uH loopstick: 1.28 MHz on 1, 0.88 on 2, 0.59 on 3, 0.40 MHz on 4, and the sums between (the AM band); a variable capacitor on VAR C tunes between them"
    t.notes = ["Any ferrite-rod AM antenna coil (about 330 uH; 50 to 100 mm long) screws into the terminal, its tap (a quarter of the turns",
               "from the ground end) to the jack.  The switch's capacitors tune it: f = 1 / (2 pi sqrt(L C)), 1.28 MHz with 47 pF down to",
               "0.40 MHz with 470 pF; combine positions for the steps between.  VAR C takes an external tuning capacitor (a 365 pF air",
               "variable with a big knob tunes the whole band alone, switches off); its frame to GND.  Into a4's LNA and the AM radio gateware."]
    t.sch_draw = lambda ctx, tt: ctx.loopstick(tt)
    return t


def tiles():
    return [tile_p1(), tile_p2(), tile_p3(), tile_p4(), tile_p5(), tile_p6(), tile_p7(), tile_p8(), tile_p9(), tile_p10(),
            tile_p11(), tile_p12(), tile_p13()]


# Board-level items that are not tiles: the holes, the identity, the ground loops in the side margins, and the
# cable-tie slots in the bottom margin that hold p13's ferrite rod along the board's edge (3.4 mm along x, a tie's
# width; two rows 5 mm apart so the tie goes down through one and up through the other, round the rod).
GND_LOOPS = [(3.0, 30.0), (3.0, 70.0), (97.0, 30.0), (97.0, 70.0)]       # board mm, one per scope channel
SLOTS = [(30.0, 92.9), (30.0, 98.6), (70.0, 92.9), (70.0, 98.6)]
FRONT_TEXT = [(50.0, 96.0, "ferrite rod along this edge, cable ties through the slots")]
BACK_TEXT = ["AMOD-P: passive building blocks for the FPGA tutorial's converters.  Each tile is one circuit with its own SMA jacks:",
             "cable DAC OUT to a tile's IN and its OUT to ADC IN.  Every jack takes +-4 V.  No power.  The handbook has each tile's",
             "expected response.  p13: a 330 uH ferrite-rod coil along this edge, under cable ties; a tuning capacitor on VAR C."]



# The back panels (gen_pcb.back_panels, Prompt 18): under each tile, what a user must know while cabling it.  The ladder
# tiles add their simulated response as a plot.
BACK = {
    "p1": ["-20 dB, 50 ohm", "-14 dB if high-Z", "IN max +-3 V"],
    "p2": ["OUT: 1 k source", "ADC on high-Z", "tau 1 us"],
    "p3": ["OUT: 1 k source", "ADC on high-Z"],
    "p4": ["Q 5.4 (coil 30)", "1: +47 pF", "2: +100 pF", "1.07-0.83 MHz"],
    "p5": ["50 ohm both", "ends", "-30 dB 18 MHz"],
    "p6": ["50 ohm both", "ends"],
    "p7": ["50 ohm both", "ends"],
    "p8": ["fs 4.000 MHz", "65 Hz wide", "Q 180,000", "drive < +-0.6 V", "step 5 Hz"],
    "p9": ["pass 437 kHz", "notch 460 kHz", "Q 1200-1900", "one peak, no", "flat passband"],
    "p10": ["IN max +-4 V", "OUT: high-Z"],
    "p11": ["50 ohm both ends", "21 ns a section", "taps x1 high-Z", "taps /10 50 ohm", "-3 dB 6.2 MHz", "cut-off 15 MHz"],
    "p12": ["on: V_LED", "off: V_IN", "1: 630 nm", "2: 596 nm", "3: 525 nm", "4: 469 nm"],     # what a loop shows, its way on and off; the QR code leaves 7.1 x 10.7 mm
    "p13": ["330 uH coil", "0.4-1.3 MHz", "VAR C: outside", "tuning cap", "then a4's LNA"],
}

# p10's response is a transfer curve, not a frequency response (its ladder is 1 k into high-Z: flat)
import backplots as BP                                 # noqa: E402
BACK_PLOTS = {"p10": BP.clipper()}


if __name__ == "__main__":
    ts = tiles()
    cells = [c for t in ts for c in t.cells]
    assert len(cells) == 16 and len(set(cells)) == 16, cells
    jacks = [(t.id + " " + j["label"], *t.to_board((j["x"], j["y"]))) for t in ts for j in t.jacks]
    bad = G.check_spacing(jacks)
    print("%d tiles, %d jacks, %d parts; jack pairs closer than %.1f mm: %s" % (len(ts), len(jacks), sum(len(t.parts) for t in ts), G.MIN_JACK_SPACING, bad or "none"))
    for t in ts:
        print("  %-4s %-18s %2d parts  %s" % (t.id, t.name, len(t.parts), t.result[:90]))
