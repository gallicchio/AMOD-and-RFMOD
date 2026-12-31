#!/usr/bin/env python3
"""AMOD-P p7, the 4.7-7.5 MHz band-pass: what its coils cost it, rev A against rev B.

    python3 sim/p7_loss.py

A coil's loss at 6 MHz is a series resistance.  Rev A's coils, from the two boards measured on 2026-11-18 (one on
ECP5-2ADC-2DAC at 50 ohm, one on an Icepi Zero; fits of all six values to magnitude and phase):
    L702  CS0603-R33J, 330 nH: 2.3-3.3 ohm fitted, 3.89 ohm its data sheet's largest DC resistance: Q 4 at 6 MHz.
    L701, L703  SDFL1608Q2R7, 2.7 uH, a multilayer ferrite rated 15 mA and tested at 50 mV: 3.3-3.8 uH and 10-14 ohm
          at the 20 mA peak a +-2 V source sends through a 50 ohm filter.  The coil's value is off as well as its Q.
Rev B's:
    L702  AHW3225C-R33J, 1210, wire on a ceramic (non-magnetic) core: 0.58 ohm at most, and no core to lose in or to
          saturate, so the DC resistance is the loss: Q 21.6 or better.
    L701, L703  TDK NLV32T-2R7J, 1210, wire on ferrite, 290 mA: Q 36 at 6 MHz (its Q curves, page 4; 30 at least at
          7.96 MHz).
Low DC resistance alone does not do it: Murata's LQW18CNR33 (0603, 0.25 ohm) reads Q 13.5 at 10 MHz on its own curve,
because its ferrite loses more than its wire.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import passive as P

F0 = 6.05e6


def esr(l, q, f=F0):
    return 2 * math.pi * f * l / q


def response(f, L1, R1, L2, R2, C1=270e-12, C2=2.2e-9, Rl=50.0):
    arm = P.series_arm(P.L(L1, R1), P.C(C1))
    return P.db(P.response([("series", arm), ("shunt", P.parallel_arm(P.L(L2, R2), P.C(C2))), ("series", arm)], f, 50.0, Rl))


CASES = [("no loss", 2.7e-6, 0.0, 330e-9, 0.0),
         ("rev A as fitted, ECP5's board (R1 9.8, R2 2.3)", 3.333e-6, 9.75, 390e-9, 2.335),
         ("rev A as fitted, Icepi's board (R1 13.7, R2 3.3)", 3.824e-6, 13.7, 336e-9, 3.29),
         ("rev A, only L702 changed (Q 21.6)", 3.333e-6, 9.75, 330e-9, 0.58),
         ("rev B, typical (Q 36, 0.58 ohm)", 2.7e-6, esr(2.7e-6, 36), 330e-9, 0.58),
         ("rev B, worst (Q 30 and 0.58 ohm)", 2.7e-6, esr(2.7e-6, 30), 330e-9, 0.58)]


if __name__ == "__main__":
    f = P.logspace(1e6, 3e7, 6000)
    for name, *v in CASES:
        g = response(f, *v)
        fp, gp = P.peak(f, g)
        sel = f[g > gp - 3.0]
        print("%-50s peak %5.2f dB at %.2f MHz, %5.2f dB at 6.25 MHz, 3 dB down at %.2f and %.2f MHz" % (
            name, gp, fp / 1e6, float(np.interp(6.25e6, f, g)), sel.min() / 1e6, sel.max() / 1e6))
