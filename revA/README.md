# Rev A, as ordered

The nine boards as they went to JLCPCB from 2026-10-29: for each, the KiCad board and schematic, the Gerbers, the BOM and
the placement file that were uploaded, the schematic as a PDF, and the handbook as it was printed for them.  Copied from
commit `2c6e02f`; the generators that made them are in this repository's history at that commit.

**Do not order from here, and do not plug a rev A board into an ordinary Pmod socket.**  Rev A's Pmod plugs are mirrored end
to end against the Pmod specification: in a standard socket the host's 3.3 V and ground land on the board's signal lines.
A rev A board plugs only into an **ECP5-2ADC-2DAC rev A**, whose sockets are mirrored the same way.  AMOD-P has no plug and
is not affected.

| host | rev A tile board | rev B tile board |
|---|---|---|
| ECP5-2ADC-2DAC rev A | plugs in | **never** |
| ECP5-2ADC-2DAC rev B, the Icepi Zero's Pmod adapter, any standard Pmod host | **never** (component side up) | plugs in |

Everything else found in rev A, on paper and on the bench, with what rev B did about it: [`../bringup/REVB.md`](../bringup/REVB.md).
The pictures in these handbooks are not copied here, so their image links are dead; the current ones are in [`../docs/`](../docs/).
