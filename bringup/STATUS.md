# AMOD and RF-MOD bring-up: where we are

Written 2026-12-30 21:42 by `bringup/run.py`.  The plan: [`../BRINGUP.md`](../BRINGUP.md); every visit's card: [`VISITS.md`](VISITS.md).

**Board on the bench: none yet (`run.py board <name>`)**
**Cabled now (as last confirmed): nothing**

## Say this to Jason first

```
A.remind: REMINDER for AMOD-A, which Jason asked for on 2026-12-30.  Agent: say all of it to Jason in your reply, and wait for the answer.
   [ ] THE PLUG.  This rev A AMOD-A goes into an ECP5-2ADC-2DAC **rev A** and nothing else.  Never into an ECP5-2ADC-2DAC rev B, the Icepi
       adapter, a standard Pmod host or a Pmod cable: 3.3 V and ground would land on signal lines.  Read the host's revision first.
   [ ] THE MICROPHONE (a12) needs 100 k from U1202 pin 3 to ground, or MIC OUT sits at a supply rail.  The right-hand end of C1206 is the
       same net and easier to reach; the nearest ground is C1207's LEFT-hand end, 7 mm to the right and down (its right-hand end is -5 V).  (REVB.md 1.16)
   [ ] THE MIXER (a9) cannot mix until R904 (3.9 k) goes to ground.  Take R904 off and put 3.9 k from its UPPER pad to the LOWER pad of
       R903, 1.3 mm to the left, which is ground.  R904's lower pad is -5 V: leave it empty and touch nothing to it.  This one
       resistor is enough in simulation (sim/a9_mixer.py).  (REVB.md 1.4)
Jason: say which reworks are done on this board, and which you leave for later.  Reworks come before the first power.
Then: run.py done A.remind "what Jason answered".  Until then the tool will not power or measure this board.
```

| board | steps done | failing | next step |
|---|---|---|---|
| AMOD-P | 0 of 11 | - | P.inspect |
| AMOD-A | 0 of 13 | - | A.remind |
| AMOD-N | 0 of 27 | - | N.inspect |
| RF-MOD | 0 of 14 | - | R.inspect |
| AMOD-C | 0 of 11 | - | C.inspect |
| PhMOD | 0 of 13 | - | H.inspect |
| IQ-MOD | 0 of 16 | - | Q.inspect |
| AMOD-M | 0 of 16 | - | M.inspect |
| AMOD-B | 0 of 9 | - | B.inspect |

