"""AMOD-P (~/pcbs/AMOD-and-RFMOD, rev A, not yet ordered): the passive board.  13 tiles of R, L, C, crystals, a
ceramic resonator, diodes and LEDs between SMA jacks; no IC, no supply, no USB, no Pmod.

The netlist out/amod_p.net (2026-10-29 21:31:51) is 3 s newer than hardware/amod_p.kicad_sch and identical in parts,
nets and pin functions to a fresh `kicad-cli sch export netlist` (KiCad 10.0.7, 2026-11-16).

Section 1 has nothing to check (the engine finds no part with a supply pin); section 2 has no differential pair
(every jack is single-ended SMA).  The discretes (D1001/D1002 1N4148W, LED1201-1204) are checked by reading in
PIN_AUDIT.md.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_p.net')
RAILS = {'GND': (0.0, 0.0)}
PARTS = {}
PAIRS = []
