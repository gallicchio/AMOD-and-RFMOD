# Rev A: AMOD-P and AMOD-A as they were made

Only these two boards were ever manufactured as rev A (ordered 2026-10-29).  For each: the KiCad board and schematic, the Gerbers, the BOM
and the placement file that were uploaded, the schematic as a PDF, the handbook as it was printed, and the tiles' geometry that the
bring-up tool reads.  Copied from commit `2c6e02f`; the generators that made them are in this repository's history at that commit, and so
are the rev A drawings of the seven other boards, which were never made.

**Do not order from here.**  The current design is rev B, in [`../hardware/`](../hardware/) and [`../out/`](../out/).

## If you have a rev A board

- **AMOD-P** works, and it is the one board that has been measured.  p7 loses 5 to 7 dB, and several tiles do not sit at the numbers printed on
  them; the measured numbers are in [REVB.md](../bringup/REVB.md) and on rev B.  It has no Pmod plug.
- **AMOD-A** has not been tested.
  - **Its Pmod plug is mirrored end to end.**  It fits only an **ECP5-2ADC-2DAC rev A**, whose sockets are mirrored the same way.  In any other
    Pmod socket the host's 3.3 V and ground land on signal lines.  Without the plug, on USB-C alone, tiles a2 to a5, a7, a10 and a12 can be used.
  - **Tile a9, the mixer, cannot work:** its bias resistor goes to the wrong rail, so no current flows (`sim/a9_mixer.py`).
    One resistor mends it in simulation: take R904 off and solder 3.9 k from its upper pad to R903's lower pad (ground, 1.3 mm to the left).  R904's
    lower pad is -5 V: leave it empty.
  - **a12's microphone side does not work as built:** the amplifier's input has no resistor to ground, so MIC OUT stays at a supply rail.  Solder 100 k
    from pin 3 of U1202 to ground (the right-hand end of C1206 is the same net and easier to reach).  The speaker side is fine.
  - Tiles a2 and a3 print 14 and 1.4 MHz; expect 7 and 0.7 MHz.
  - The -5 V supply gives 40 mA, which is less than every tile at once needs: switch on what you use.

What else was found, and what rev B did about it: [`../bringup/REVB.md`](../bringup/REVB.md).
