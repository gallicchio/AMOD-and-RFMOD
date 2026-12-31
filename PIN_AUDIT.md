# Pin audit: AMOD and RF-MOD

**Rev B (2026-12-30): `python3 scripts/check_pins.py` passes on all nine boards**, and the `out` stage of the build runs it.  534 supply, reference and
ground pins are compared with their data sheets at the worst case of USB power, and 149 lines are followed to the pin they are for.  The tables are in
[`scripts/pin_audit/`](scripts/pin_audit/), each limit with the data sheet's line.  Seven rows are known and stay: AMOD-A's mixer and IQ-MOD's three
RF chips fall just short of their data sheets when USB is at its 4.75 V minimum (`KNOWN` in the script says why).

It also looks for an amplifier input that nothing holds at a direct voltage.  Writing that found a fault in rev A that the audit below had passed:
AMOD-A's microphone amplifier ([REVB.md](bringup/REVB.md) 1.16).

Everything from here on is the audit of **rev A**, as it was written on 2026-11-16.

# Rev A (2026-11-16)

Why: ECP5-2ADC-2DAC rev A lost its USB port to a supply pin fed 1.8 V instead of 3.3 V and a swapped D+/D-, after
its pin audit and five reviews passed both.  This is the check that `~/OpticsPCBs/CLAUDE_PCB.md` (its top block and
section 10, gate 2a-2c) now requires, run on all nine boards and the Icepi Pmod adapter, following
`~/OpticsPCBs/tools/pin_audit/BRIEF.md`.  Some rev A boards **have been ordered and have come in, untested** (Jason,
2026-11-16; README line 12 still says otherwise), so each change below is rework on those boards or a rev B change,
settled at bring-up.

The netlists are current: each `out/<board>.net` is 3-4 s newer than its schematic, and each is identical (parts,
values, footprints, every net, every pin's function and type) to a fresh `kicad-cli sch export netlist` made on
2026-11-16.

Severity follows the brief:
- **BLOCKER:** the board cannot work, or a part is damaged.
- **HIGH:** a function is dead, or a part is outside its recommended range at the design's nominal input (USB at
  5.0 V).
- **MEDIUM:** a margin is gone: in range at 5.0 V, out of range toward USB's 4.75 V minimum or under heavy load.

## 1. Red flags

No BLOCKER.  No polarity fault: every pair and every discrete lands the right way round.

| sev | board, tile | finding | evidence | on a built board | change |
|---|---|---|---|---|---|
| **HIGH** | AMOD-A a9 (mixer) | The MC1496's bias resistor R904 (3.9 k) returns BIAS (pin 5) to -5V, which is also VEE (pin 14).  It should go to ground. | R904.1 /a9_BIAS = U901.5; R904.2 = -5V = U901.14.  MC1496DR2G_C7295.txt:208-212: I5 = (V- - 0.75)/(R5 + 500), "R5 is the resistor between Pin 5 and ground".  The generator (`boards/amod_a.py:601, 616`) writes "3.9 k from BIAS to -5 V (1 mA)": the 1 mA is the ground-return figure. | Pin 5 sits at VEE, so the tail current is zero: no mixing, and IF OUT sits at VS. | R904 pin 2 to GND: I5 = (5 - 0.75)/4.4 k = 0.97 mA. |
| **HIGH** | AMOD-M m4, m5, m7 (DRV8251A x3) | On USB alone, VMOT is below the DRV8251A's 4.5 V minimum and inside its lockout band. | U301/U401/U402 pin 5 on /VMOT = +5V through SS34 D203.  4.65..5.25 - VF (up to 0.55 V, other_SS34_C8678.txt:74) = 4.10..4.9 V.  fetched_drv8251a.txt:217 "VVM 4.5 48 V"; :290-294 UVLO rising 4.15-4.45 V, falling 4.05-4.35 V. | At 5.0 V USB with a motor running, VM is about 4.4-4.5 V.  The drivers may not start, or may drop out under load.  From the 5-16 V jack they are fine. | Say "motors need the jack" on the silk and in the handbook, or replace D203 with an ideal-diode or P-FET OR. |
| **HIGH** | PhMOD h4 (DRV8876 and its MON op amp) | On USB alone, VM is below the DRV8876's 4.5 V minimum, and the OPA810 MON buffer U402, also on VM, is below its 4.75 V minimum.  This settles REVB 2a.11, which was a reviewer's reading. | U401.11 and U402.5 on /h4_VM = /h4_VS through B5819W D401: 4.04..4.65 V (other_B5819W_SL_C8598.txt:57).  DRV8876PWPR_C575551.txt:268 "VVM 4.5 37 V"; :386-389 UVLO rising 4.3-4.6 V, falling 4.2-4.5 V.  fetched_opa810.txt:211 "VS 4.75 27 V". | It starts marginally at light load on 5.0 V USB.  At the 1.3 A chopping limit VM falls to about 4.0-4.3 V and the driver drops out.  MON reads with an under-supplied op amp. | Say "12-18 V" on the silk; power U402 from h4_VS, not VM; or use a lower-drop OR. |
| **HIGH** | AMOD-C c5 (TMUX4053) | The analog switch's VDD is below its 5 V minimum. | U501.16 on /c5_VS (4.64..5.25 V).  fetched_tmux4053.txt (TI, current): "VDD Positive power supply voltage 5 24 V", note (1) "the minimum VDD and VSS are met". | About 4.9 V at a 5.0 V source.  It will probably switch, with higher on-resistance, but the data sheet promises nothing below 5 V. | Accept it and document it, use a switch rated from 1.8-2.7 V (a TMUX1xxx or 74LVC1G3157 class part), or feed VDD from a higher rail. |
| **HIGH** | AMOD-C c7 (LF398) | The sample-and-hold runs below its +-5 V minimum on both rails. | U701.12 on /c7_VS (4.64..5.25 V), U701.3 on -5V (-5.25..-3.65 V).  LF398MX_NOPB_C2864267.txt:253 "ensured over a supply voltage range of +-5 to +-18 V, and an input range of -VS + 3.5 V <= VIN <= +VS - 3.5 V". | Both rails are about 4.6-4.9 V.  The guaranteed input range shrinks to about -0.8..+1.2 V, which excludes the handbook's IN = -1 V. | Limit IN to -0.7..+1 V in the handbook and silk, or give c7 +-6 V or more. |
| MEDIUM | AMOD-A a9 | Even with R904 fixed, +-5 V cannot meet the MC1496's three bias rules. | MC1496DR2G_C7295.txt:225-227: carrier - signal >= 2.7 V (here 2.3-2.6 V), collector - carrier >= 2 V (here about 1.0 V).  The VEE row also fails at a loaded -5V (-3.65 V against <= -3.95 V). | Low headroom and poorer linearity.  The part is characterized at +12/-8 V. | Measure it at bring-up, or raise the collector supply. |
| MEDIUM | AMOD-A (AMOD-B close) | The -5V load with every op amp tile on exceeds the LM2664's 40 mA rating. | AMOD-A: 7 OPA810 (3.7 mA typ, 4.6 max, fetched_opa810.txt:336), the OPA847 (18.4/18.9 mA, OPA847IDBVR_C160422.txt:218) and the -5V LED: 47 mA typ, 54 mA max, plus a10's sink.  LM2664: IL 40 mA, ROUT 12-25 ohm (:205, :209).  AMOD-B: 32-39 mA. | -5V sags to about -4.4 V typical and as low as -3.2 V worst case.  Negative swing is lost, and the c7/a9 rows above get worse. | Budget the tiles that are on, or use a larger inverter in rev B. |
| MEDIUM | AMOD-C c2; PhMOD h6, h10 | Four OPA810s run single-supply on a 5 V tile rail; their minimum total supply is 4.75 V. | U203.5 on /c2_VS; U601.5 on /h6_VS; U1001.5 and U1002.5 on /h10_VS (4.64..5.25 V).  fetched_opa810.txt:211. | In spec at a 5.0 V source.  Out of spec at USB's 4.75 V minimum, or under heavy board load. | Return V- to -5V where the board has it, or use an op amp specified from 2.7 V. |
| MEDIUM | IQ-MOD q1, q2, q7 | The ADL5375, ADL5380 and ADL5611 need 4.75-5.25 V; their switched rails go to 4.62-4.64 V at USB's minimum. | U101.18/24 /q1_VS; U201.6/13/24 /q2_VS; U702.3 via L701 from the TPS22917.  ADL5375-05ACPZ-R7_C579150.txt:295, ADL5380ACPZ-R7_C579152.txt:139, ADL5611ARKZ-R7_C208262.txt:201. | About 4.8 V at a 5.0 V source and the board's ~0.9 A (the PTC alone drops ~70 mV).  Gain, IP3 and bias degrade near 4.75 V. | Require the kit's 5.1 V / 3 A supply on the silk, or a lower-drop input path in rev B. |
| MEDIUM | PhMOD h1 | The TPS65131's set points sit at the edges of its adjustable range. | -15V = -1.213 x 1.3M/105k = -15.02 V nominal, -15.80..-14.25 V worst case, against VNEG -15..-2 V (TPS65131RGER_C87663.txt:241).  +15V is 14.89 V nominal, 14.33..15.46 V worst case, against VPOS <= 15 V (:240). | Probably regulates, but it is outside the specified range in the worst case.  Both stay below the 17 V absolute maximum, and the THS3491 (+-7..+-16 V) is fine. | R102 to 1.27 M (about -14.7 V), and trim the positive divider likewise. |
| MEDIUM | RF-MOD r10/r13 | With r10 switched off, programming r13 (shared SDATA/SCLK), LE, and REF when cabled drive the unpowered MAX2871 past VCC + 0.3 V. | /PMOD2 -> U1002.2 and U1301.47; /PMOD3 -> U1002.1 and U1301.48; /REF25 via C1007 -> U1002.29.  MAX2871.txt:82 "All Other Pins to GND -0.3V to VCC_ + 0.3V". | It back-powers r10's 3.3 V through the input clamps.  This confirms REVB 2a.9 from the data sheet and extends it to REF. | Keep r10 on while r13 or REF is in use; rev B: 1 k in series on the shared lines, or one switch for both. |
| MEDIUM, *uncertain* | AMOD-B b3 (DRV8311H) | SOA and SOB are pulled below their -0.3 V absolute maximum while the DRV8311 sleeps, which is the default with SW301 off. | Each output has 3.3 k + 10 k to -5V (R309/R310, R307/R308).  fetched_drv8311.txt:412 "SOx -0.3 V"; :2858 in sleep the sense amplifiers and AVDD are off. | About 0.33 mA into each pin's ESD diode, the pin near -0.6 V.  TI gives no injection rating.  Settle it by measuring SOA with b3 off. | A Schottky clamp to GND, or move the offset network behind a buffer. |
| LOW | IQ-MOD q3, RF-MOD r10, r13 | The lock-detect LEDs are driven straight from LD through 1 k (about 1.5 mA). | MAX2871.txt:221-224 output high specified at 0.3-0.5 mA.  The TRF3722 gives no current (TRF3722:516). | Dim LEDs. | 2.2-4.7 k, or a buffer. |
| LOW | IQ-MOD q3, q11 | (a) The MAX2871 is driven by host lines while q3 is off (as RF-MOD above, but here only a misuse can do it).  (b) The SKY13370's V1 and V2 (IO5, IO8) float with no host. | MAX2871.txt:82; SKY13370 truth table. | Back-powering; with no host the switch state is undefined. | Driver discipline; 100 k pull-downs. |
| LOW | IQ-MOD q8 | A DC short on ANT puts 330 mA through R801 (10 ohm, 0402, 1/16 W), because the TPS7A20 limits at 360 mA minimum (TPS7A20.txt:338) instead of folding back. | R801 between /q8_V33 and /q8_VA. | R801 burns open; antenna bias is lost. | The handbook's DC block; rev B: a PTC, or 47 ohm in 0603. |
| LOW, *uncertain* | IQ-MOD q1 | The baseband bias networks balance only for a 0 ohm source, but the ECP5 DAC is 50 ohm. | R101 150, R106 68, R102 510, R103 91 on IBBP; R104 510, R105 56 on IBBN. | About 34 mV of I and Q offset; carrier roughly -17 dBc untrimmed, not "near 40 dB". | Trim with DAC offset; settle by measuring IBBP-IBBN with the ECP5 board connected. |
| LOW | RF-MOD r9 | REF OUT into 50 ohm asks the 74LVC1G17 for 33 mA against 24 mA IOH (fetched_sn74lvc1g17.txt:201-203). | 3.3 V over 51 + 50 ohm. | About 1.3-1.4 Vpp, not the silk's "1.6 V p-p". | Correct the silk, or use a stronger buffer. |
| LOW, *uncertain* | RF-MOD r9, r10, r13 | (a) X901's pad 1 ("E/D or N.C.") floats, and the TC32H4 drawing does not say which this part has.  (b) REF reaches both PLLs at full 3.3 Vpp, unterminated: at or just over TRF3722:447 (3.3 Vpp) and MAX2871.txt:124 (VCC).  (c) U1302 (TLV75733) dissipates 0.64 W typical, 0.85 W worst, with theta-JA 100 C/W. | X901.1 unconnected; /REF25. | REF missing or intermittent; ringing; U1302 may run hot. | A scope at /r9_OSC and REF IN, and a thermal camera, at bring-up.  Rev B: tie pad 1 to +3V3 and add a pad or terminator on REF. |
| LOW | AMOD-A a6, a11, a12 | Host lines drive tile inputs while the tile is off: IO8 into the TLV3501, IO2 into the PAM8302 through 10 k, IO3/IO4 into the DRV8837. | REVB 2a.8 covers the DC path. | About 0.3 mA back-powering through the clamps. | Driver discipline. |
| LOW | AMOD-A a12 | The PAM8302A's SD is tied straight to VDD; the data sheet recommends releasing it 1-100 ms after VDD (PAM8302AASCR_C113367.txt:335). | | Possible pop at power-on. | None needed. |
| LOW (document) | AMOD-C c5 | The handbook gives the c5 integrator as inverting (`HANDBOOK_amod_c.md:159`, OUT = -(1/RC) int IN), but the netlist and its own two-phase drive make it non-inverting.  `bringup/tiles.py:265` models -100 and compares only the magnitude, so the bench will not catch it. | | A student sees OUT move with IN. | Correct the handbook and the model; confirm with a DC step. |
| INFO | AMOD-B b5 | MT6701 MODE (pin 2) is open, while MagnTek's SSI reference circuit ties it to VDD.  It is not a fault: MagnTek's Rev 1.8 pin table gives MODE (and Z/CSN, pin 8) a built-in 200 k pull-up, so open selects I2C/SSI. | fetched_mt6701.txt Fig. 23 (p.22); fetched_mt6701_cn.txt:121-122, :139-140 "内置200KΩ 上拉电阻". | The board worker flagged this as HIGH *uncertain* from memory; the data sheet clears it. | Optional: tie pin 2 to pin 1 (adjacent). |
| INFO | AMOD-B b5/b6 | REVB 2a.1 is half settled.  IO6 (CS ENC, also the 74LVC1G125's OE) is held high by that 200 k pull-up when no host holds it, so the buffer is off.  IO8 (CS IMU) depends on the LSM6DSO, whose sheet is not on disk. | as above | | |
| INFO | all plug boards | The Pmod plug footprint's docstring (`scripts/gen_footprints.py:190-193`, also `parts.py:185`) says "pad k (odd) is Pmod pin (k+1)/2".  The netlists and `check_outputs.check_pmod` use pin = f(13 - pad).  The docstring is stale. | Re-derived from the generated land pattern: odd pads sit nearest the body (the lower row at the face) and pads 11/12 at the IO1 end.  The netlist mapping puts IO1-4 on the upper row and IO1 at the same end as a KiCad horizontal socket's pin 1.  So it mates pin-for-pin with the Icepi adapter's J3 (and with a KiCad-numbered host). | | Fix the docstring.  Before the first plug-in, check with a meter that plug pad 2 meets the host's 3.3 V. |
| INFO | IQ-MOD | `boards/iq_mod.py:590` and DESIGN_NOTES:143 call IO7 "the modulator's output disable", but DSOP is grounded and Pmod pin 9 is open.  The host profile follows the netlist. | | | Correct the documents. |
| INFO | IQ-MOD q7, PhMOD h9 | The noise sources run an MMBT3904 base-emitter junction in reverse breakdown, which is intended.  Breakdown is guaranteed only above 6 V (MMBT3904_RANGE_100-300__C20526.txt:32), and about 8.3 V is available. | | A unit that breaks near 9 V gives little noise. | Measure the emitter current at bring-up. |
| INFO | AMOD-C | Thin margins that still pass:<br>- the MAX7410 clock needs 4.5 V and gets about 4.54 V;<br>- TLV62568 FB reaches -0.29 V against -0.3 V with c2 off and TRIM at -2 V;<br>- c2's LDO heads for thermal shutdown above LOAD = 1 V;<br>- with c6 off, +3V3 back-feeds the OPA2810 inputs at about 0.3 mA;<br>- U603 drives IO7 continuously, so the host must keep IO7 an input. | | | |
| INFO | USB boards | The SMAJ5.0A on +5V (VRWM 5.0 V, VBR 6.40 V min, IR 800 uA at VRWM: other_SMAJ.txt:88) sits above its standoff on a 5.25 V USB source, or a 5.5 V Type-C vSafe5V source. | | Some leakage; it does not clamp. | None. |

**No REVB pointer was written.**  `gallicchio/AMOD-and-RFMOD` is a public repository: the GitHub API answers
unauthenticated, and the brief allows only this file in public repositories.  For whoever keeps `bringup/REVB.md`, the
one row the brief would have added under section 1 is:

`| 1.4 | AMOD-A a9; AMOD-M m4/m5/m7; PhMOD h4; AMOD-C c5, c7 | Pin audit 2026-11-16: five HIGH findings (a9's MC1496 bias resistor to -5V instead of GND; DRV8251A and DRV8876 VM below 4.5 V on USB alone (settles 2a.11); TMUX4053 VDD < 5 V; LF398 below +-5 V) | ../PIN_AUDIT.md section 1 | predicted | see PIN_AUDIT.md |`

## 2. What was covered

| board | ICs tabled | supply, ground, reference and NC rows (FAIL) | lines traced by the engine | MEMORY rows | engine RESULT |
|---|---|---|---|---|---|
| AMOD-P | 0 (passive) | 0 | 0 (single-ended SMA only) | 0 | PASS |
| AMOD-A | 16 | 45 (2) | 17 | 0 | FAIL: the a9 rows above |
| AMOD-B | 20 | 62 (0) | 17 | 6 (LSM6DSO) | PASS |
| AMOD-C | 21 | 70 (4) | 21 | 0 | FAIL: c2, c5, c7 above |
| AMOD-M | 22 | 74 (3) | 10, plus 9 by reading | 0 | FAIL: DRV8251A VM |
| AMOD-N | 2 | 13 (0) | 10 | 0 | PASS |
| IQ-MOD | 16 | 101 (6) | 29 | 0 | FAIL: ADL5375/5380/5611 |
| PhMOD | 15 | 62 (7) | 9, plus by reading | 0 | FAIL: h1, h4, h6, h10 |
| RF-MOD | 15 (14 U + the X901 TCXO) | 109 (0) | 34 | 1 (X901 tolerance) | PASS |
| Icepi adapter | 0 (connectors) | 0 | 0 | 0 | PASS |
| **total** | **127** | **536 (22)** | **147 (+9)** | **7** | |

Every one of the 22 FAILs is a finding in section 1.  None is a table mistake left standing.  Two table mistakes were
found and fixed:
- The shared 3.3 V row first added 19 mV of load regulation to a +-1.5 % that already covers 1-300 mA, so every LDO's
  OUT failed against the rail.
- RF-MOD's two pair rows could never pass by construction.

Beyond the tables, these are also MEMORY:
- the USB source range, 4.75-5.25 V at the receptacle (the USB spec is not on disk);
- the Icepi Zero's header rails;
- the NCE6020AK pinout (no data sheet could be fetched; the standard DPAK G-D(tab)-S).

**By reading, every board:**
- **Pins chosen by number:** every pin map in `boards/<board>.py` and the symbols' pin names in each netlist were
  checked against the data sheet tables by function.  This covers all 48 TRF3722 pins, all 32 MAX2871 pins, the
  custom MAX2659, SKY13370, HHM22137A1 and ADL5350 land patterns, the SOT-89 tabs, and the Pmod pads under the 13 - p
  rule.  No mismatch; one stale docstring (INFO above).
- **Enables and straps:** all are tied as their data sheets require:
  - LM2664 SD, TPS7A20 EN and TLV3501 SHDN;
  - OPA847 DIS, MAX2871 CE and RFOUT_EN;
  - QPL9547 SD, ADL5375 DSOP and ADL5380 ENBL;
  - DRV8876 PMODE/IMODE, the DRV8311H four-level straps (Hi-Z, legal), and the ICL7660A LV pin.
- **Floating with no host:** the inputs already listed in REVB 2a (2a.1, 2a.3-2a.6) were re-checked against their
  data sheets.  2a.1 is refined above.
- **Logic levels:**
  - Every host line is 3.3 V LVCMOS into an input whose VIH it meets.
  - Every output that reaches a Pmod line comes from a 3.3 V part.
  - The Pmod plugs' VCC pins (pads 1, 2) are used only on AMOD-N.
- **Regulators:** input ranges, dropout and outputs against loads were checked for:
  - the TPS7A2033s (1.3 V of headroom over a 145 mV dropout);
  - the TLV75733 (thermal: LOW above);
  - the TLV62568 (3.6 V with TRIM open);
  - the MT3608 (+8V = 0.6 x (1 + 12k/1k) = 7.8 V nominal, 7.50-8.10 V; the name agrees);
  - the TPS65131 (MEDIUM above), the ICL7660A, the LM2664s (MEDIUM above), the DRV8311H's AVDD and the TPS22917s.
- **No rail's name disagrees with its derived voltage.**

**Pairs and signs** (traced in the netlists; every one matches the handbook unless section 1 says otherwise):
- **RF-MOD:**
  - RFOUTA+ and RFOUTA- each reach their own jack.
  - I IN reaches BBI_P and Q IN reaches BBQ_P, with the N pins forbidden and biased at 0.251 V.
  - Jack to pin gain is 0.25.
- **IQ-MOD:**
  - I IN reaches IBBP and Q IN reaches QBBP (gain +0.34); LO reaches LOIP.
  - The ADL5380's RF lands on RFIN (-) with RFIP AC-grounded, a 180 degree rotation, which q2's LO from OUT A- cancels
    in the handbook's loop.
  - IHI/QHI go to +IN.
  - OUT A+/- go to RFOUTA+/-.
  - On q11 the jacks reach the matching throws.
- **AMOD-A:**
  - Every op amp tile is non-inverting (a2 x10.1; a3, a4, a5, a11, a12 x101).
  - a9: RF reaches SIG+, LO reaches CAR+, IF comes from OUT+.
  - On a12, speaker pin 1 is VO+.
- **AMOD-B:**
  - b12: DO = +I (V/A).
  - b11: positive for current out of OUTA.
  - b10 = 0.39 (HALL - 2.5); b7 = 0.51 (ANG - 1.65).
  - Motor terminal pins 1/2/3 are phases C/B/A.
- **AMOD-C:**
  - Pmod lines go from pad to chip by function.
  - c9's differential pair and mirror sides are correct.
  - c6's loops are both negative.
  - c7: LOGIC high = sample.
  - c5 is the sign error in section 1.
- **AMOD-M:**
  - m3 V = (M1 - M2)/13.
  - m7 load = +4 IN.
  - m11 = +201 (S+ - S-).
  - The four INA181s have IN+ on the correct side of each shunt.
  - The m4 stepper puts each driver's OUT2 on its coil's + pin, as documented.
- **AMOD-N:** the transformers (TC1-1TG2+, TC4-1W+) are dot to dot, non-inverting.
- **PhMOD:**
  - h2 x10.3, h3 x12, h5 and h9 x9.9, h6 x101.
  - h4 MON is 1.5 V/A.
  - h7 REFL/INC = (ZL - 50)/(ZL + 50).
  - h10 is 100 mA/V.

**The Pmod mating, re-derived from geometry.**
- The plug's land pattern (generated from JLCPCB's PZ254R-12-12P drawing): odd pads at y = +1.27 sit nearest the
  body, so they form the lower row at the mating face.  Even pads are the upper row.  Pads 11 and 12 are at +x, which
  is the left end seen from behind a plug facing +y.
- The netlists put IO1-IO4, GND, VCC on the even (upper) row, with IO1 on pad 12, and IO5-IO8 below them.
- The Icepi adapter's J3 (KiCad PinSocket_2x06 horizontal, F.Cu, rotated 180 deg at the board's right edge) has
  IO1-IO4, GND, VCC on its odd row, farthest from the body (the upper row), with pin 1 at the matching end.
- So IO1 meets IO1 and 3.3 V meets 3.3 V.  The adapter's J1 map matches its README and the Raspberry Pi header
  layout: IO1-8 on header pins 10, 27, 36, 40, 8, 22, 28, 38; 3.3 V on pin 1; GND on 6, 9, 14, 20, 25, 30, 34, 39.
- The adapter's files are identical to its generator's output in `~/OpticsPCBs/IcepiZeroADCDAC/adapters/out/`.

**Discretes: all 128 (68 transistors, 36 diodes, 24 LEDs) pass against their data sheets.**

| part | where | pins (netlist) | data sheet |
|---|---|---|---|
| AO3401A P-FET, SOT-23 | 53 places: 52 tile power switches, plus PhMOD Q1003 | 1 G, 2 S, 3 D | AOS "SOT23 Top View" (fetched_ao3401a.txt:18-30).  Scripted over all 52 tile switches: source on the supply rail, drain on the tile's `_VS`, gate on a slide switch whose throws are that rail and GND.  VGS is at most -8 V (RF-MOD's +8V), within +-12 V. |
| AO3400A, 2N7002 N-FETs, SOT-23 | AO3400A: A Q802, C Q202, M Q802/Q803, PhMOD Q1004.  2N7002: PhMOD Q1002 | 1 G, 2 S, 3 D | AOS drawing; 2N7002_C8545.txt:13-16 "1. GATE 2. SOURCE 3. DRAIN" |
| MMBT3904, SOT-23 | 5 places | 1 B, 2 E, 3 C | MMBT3904_RANGE_100-300__C20526.txt:12-14 |
| BCM857BS, SOT-363 | C Q902 | 1 E1, 2 B1, 3 C2, 4 E2, 5 B2, 6 C1 | Diodes p.1 "Top View Pin-Out" (drawing) |
| DMMT3904W, SOT-363 | C Q903, Q1002 | 1 B2, 2 B1, 3 C1, 4 E1, 5 E2, 6 C2 | Diodes p.1 "Device Schematic and Pin-Out" (drawing) |
| NCE6020AK, TO-252-2 | M Q602 | 1 G, 2 D (tab), 3 S | MEMORY: no data sheet could be fetched |
| BAT54S (Changjing), SOT-23 | C D1201 | 1 A, 2 K, 3 common | Nexperia's sheet (other_BAT54S_215_C47546.txt:38-42).  *uncertain* only because it is another maker's sheet |
| SMS7630-006LF, SOT-23 | N D601 | 1 K, 2 A, 3 A/K | Skyworks Table 1 "Reverse Series Pair" (drawing, read at 600 dpi) |
| BB133, SOD-323 | N D901, PhMOD D801-D804 | 1 K, 2 A | Shikues p.1 "1 CATHODE 2 ANODE" (image-only PDF) |
| 1N4148W, B5819W, SS34 | P, M, PhMOD, B, RF | 1 K, 2 A; the footprint's pad 1 is the band | The cathode-band statements in their sheets |
| SMAJ5.0A, SMAJ24A, SMBJ12A, SMBJ16A (unidirectional TVS) | the USB +5V on every board; B and M VMOT; M's m6 clamp | The bidirectional TVS symbol (A1, A2) on D_SMA/D_SMB | Pad 1, the cathode band (other_SMAJ.txt:191), is on the positive node every time: +5V, /VMOT, and /m6_ZK, which is the coil's drain side through J605 2-3 |
| LEDs, 0805 | every board | 1 K, 2 A | Every anode is toward the positive node.  Which end of the real part carries the mark is part of the deferred placement-rotation question. |

## 3. Not checked, and why

- **Anything measured.**  No board has been built or powered (`bringup/STATUS.md`).  Every rail is derived, and the
  +5V low end assumes 4.75 V at the source less 0.10 V.  A board drawing ~0.9 A (IQ-MOD, RF-MOD with every tile on)
  loses ~70 mV more in the PTC (MF-MSMF200, R1max 0.080 ohm), which worsens every MEDIUM supply row.
- **The LSM6DSO** (6 MEMORY rows): ST's site returned nothing to a plain fetch, and LCSC/JLCPCB refuse scripts.
- **The NCE6020AK's pinout and gate threshold**: no sheet.
- **The X901 TCXO's supply tolerance and pad 1 function**: the drawing is a picture with no E/D statement.
- **USB-C current**: the boards carry only Rd on CC, so they get the source's default current unless the source
  advertises more.  The kit's 3 A supply is assumed.
- **The Icepi Zero's own GPIO-to-ball mapping**: that belongs to `~/OpticsPCBs/IcepiZeroADCDAC`, the adapter's source.
- **Things outside a pin audit**: RF matching, loop-filter values, the QFN land patterns from the standard KiCad
  libraries, Gerber geometry, and dynamic or thermal behaviour beyond the estimates above.
- **The JLCPCB placement rotations (CPL)**: deferred to ordering day, as the project says.

## 4. Where the configs and outputs are

Everything is in `~/OpticsPCBs/tools/pin_audit/boards/`, run with the shared engine (unchanged):

`python3 ~/OpticsPCBs/tools/pin_audit/pin_audit.py <config> -v > <same name>.out`

- `_AMOD-and-RFMOD_common.py`: the shared rails (+5V, -5V, +3V3, switched tile rails) with their derivations; tables
  for the parts several boards share (LM2664, TPS7A2033, OPA810 split and single supply, TLV3501, OPA847, OPA2171,
  INA181, DRV5055, QRE1113, TPS22917, MAX2871, QPL9547); and `rename()`, a workaround for the engine keying tables by
  value.  RF-MOD's U1302 TLV75733 shares the value "3.3V" with the TPS7A2033s.
- `AMOD-and-RFMOD_<board>.py` and `.out` for amod_p, amod_a, amod_b, amod_c, amod_m, amod_n, iq_mod, phmod, rf_mod
  and icepi_adapter.  Each config's comments give every board-specific rail's source and arithmetic.
- The Icepi adapter's netlist and the fetched data sheets (with their URLs in the common file's docstring) are in the
  auditing session's scratch area.  A cleared scratch area means re-exporting with
  `kicad-cli sch export netlist` (KiCad 10.0.7) and re-fetching.

## Check 3: connectors against their drawings (2026-11-16)

**What.**
- Every connector on the nine boards, and the Icepi adapter copy's J3 as it meets the plugs. Everything is worked
  out from the placed pads in `hardware/*.kicad_pcb` and `icepi_adapter/`.
- The brief is `~/OpticsPCBs/tools/pin_audit/BRIEF_CONNECTORS.md`.
- Script: `~/OpticsPCBs/tools/pin_audit/connectors/AMOD-and-RFMOD.py`; output beside it as `AMOD-and-RFMOD.out`;
  helpers in `connectors/_ECP5_2ADC_2DAC_lib.py`.
- **Parser check (section 0 of the output).** The computed pad positions were compared with the routed track ends:
  every plug's netted pads have a same-net track end on them.
- **Some rev A boards are built** (ordered and in, untested), so every Pmod row below describes real plugs.

**The truth for the Pmod.** Digilent Pmod Interface Specification 1.3.1
(`~/OpticsPCBs/IcepiZeroADCDAC/datasheets/pmod-interface-specification-1_3_1.pdf`), rendered and read:
- **p.4, fig. 2** ("Spec B"): a module's plug on its west edge, top view. Pin 1 is at the north. The 1-6 column is
  0.25" from the edge and the 7-12 column 0.15".
- **p.5, fig. 5:** a host socket on its east edge, top view. Pin 1 is at the north, and the 1-6 column is again the
  one farther from the edge.
- Pins 1-6 are the row farther from the edge, which on a right-angle part is the upper row. Two spec parts therefore
  mate upper to upper, with pin 1 on pin 1.

**The plug.** XFCN PZ254R-12-12P. Its land pattern is LCSC's (cached in `scripts/easyeda_cache.json`):
- the odd pads are at +1.27 and the even pads at -1.27;
- the pins are drawn on the +y side, from 5.37 to 11.31.

So the odd row is the one nearer the pins' exit: the lower row.

**Jason's decision (2026-11-16).** "The ECP5 and PMOD boards need to be fixed in their REVBs to match the standard.
I will mark the existing boards as special and wrong and not to be used with standard PMODs." The rev A plugs are
therefore reported as **non-standard and marked**: they mate only with the other rev A parts. Every rev B goes to the
spec.

### Red flags

| severity | boards | connector | finding | evidence (pads; drawing) | on a built board | workaround / fix |
|---|---|---|---|---|---|---|
| **HIGH** (settles the INFO row above on the plug's numbering, and the summary's "AMOD plugs" row; no longer *uncertain*) | AMOD-A J1104, AMOD-B J305, AMOD-C J904, AMOD-M J304, AMOD-N J803, IQ-MOD J304, PhMOD J505, RF-MOD J1004 | **Every plug is mirrored end to end** against fig. 2. The rows are right: IO1-4 are in the upper row. The ends are swapped: IO1 (/PMOD1, pad 12) is at the end where the spec puts pin 6 (VCC). /PMOD_VCC (pads 1-2) is at the end where the spec puts pin 1. | **Placement.** Each plug is on F.Cu, rot 0, at the south edge, with its pins leaving southwards.<br>**Rows.** The even pads (y = 95.23) are farther from the pins' exit, so they are the upper row.<br>**Ends.** For a module whose pins face south, fig. 2 puts pin 1 at the west end of the upper row. Here pad 12 (/PMOD1) is at the east end and pad 2 (/PMOD_VCC) at the west end.<br>The script finds all eight "mirrored end to end". | **On a spec host, upright** (a Digilent board, the ECP5's rev B, or the Icepi adapter as now being fixed; 4-6 faults per plug):<br>- the host's 3.3 V drives /PMOD1 and /PMOD5 directly;<br>- the host's GND sits on /PMOD2 and /PMOD6;<br>- the plug's GND sits on the host's IO2 and IO8;<br>- pads 1-2 (/PMOD_VCC, joined on every board but AMOD-N) tie the host's IO1 to its IO7;<br>- AMOD-N's /PMOD_VCC rail gets host IO1/IO7 instead of 3.3 V.<br>Any plug-side output on PMOD1, 2, 5 or 6 fights a supply rail.<br>**On rev A partners, upright:** the plugs mate pin for pin with the ECP5's rev A J303/J304 and with the old Icepi adapter (the copy in `icepi_adapter/`), with 0 faults. | **Rev A** (marked non-standard):<br>- Use the plugs only with the ECP5 rev A sockets and the old adapter.<br>- On a spec host, **turned over** (component side down), each plug has 0 faults. The power lands right, AMOD-N gets VCC, and the plug's /PMOD1-4 meet the host's IO7-10 and its /PMOD5-8 meet the host's IO1-4, in the same order. Check mechanical clearance first: these are 100 mm boards.<br>**Rev B:** on the same footprint and placement, put Pmod pin k on pad 2k and pin k+6 on pad 2k-1 (rev A: pin k on pad 14-2k). The script derives this from fig. 2. `scripts/check_outputs.check_pmod`'s 13 - p rule must change with it. |
| MEDIUM (consistency) | the Icepi adapter, both copies | J3 | **The two copies of the adapter now disagree.**<br>- The original, `~/OpticsPCBs/IcepiZeroADCDAC/adapters/`, is being changed by another session (read only, as found during this run). Its J3 now carries PMOD1 at the north end of the upper row and +3V3 on pads 1-2, as the spec does. It mates the rev A plugs only turned over.<br>- The copy in `icepi_adapter/` is still the old mirrored J3, the same as the ECP5's rev A sockets. | The script's section 2: the copy is "mirrored end to end"; the original as found matches the spec. Summary table: "Icepi copy" against "Icepi orig". | A rev A plug in an adapter built from the new original, upright: the same 4-6 faults as on any spec host. | Mark which adapter files are rev A. Refresh `icepi_adapter/` from the original once that work is final and the plugs go to rev B. Until then, an adapter from the new files takes rev A plugs only turned over. |
| INFO | all plug boards | Pmod plug | The INFO row in section 1 says the plug "mates pin-for-pin with the Icepi adapter's J3 (and with a KiCad-numbered host)". That holds only for a KiCad socket placed as the ECP5's and the old adapter's are: rotated 180° at an east edge, pin k on pad 2k-1. It does not hold for a host built to the spec. | | | Read with the HIGH row above. |

**No other connector fails.**

### What meets what (Pmod)

Faults are counted where a supply pin meets a signal, or VCC meets GND. Each cell is upright / turned over.

| plug | spec host (fig. 5) | ECP5 rev A J303/J304 | Icepi copy J3 (`icepi_adapter/`) | Icepi original J3 (as found) |
|---|---|---|---|---|
| AMOD-A | 4 / 0 | **0** / 4 | **0** / 4 | 4 / 0 |
| AMOD-B, AMOD-C, AMOD-M, IQ-MOD, RF-MOD | 6 / 0 | **0** / 6 | **0** / 6 | 6 / 0 |
| AMOD-N | 5 / 0 | **0** / 5 | **0** / 5 | 5 / 0 |
| PhMOD | 5 / 0 | **0** / 5 | **0** / 5 | 5 / 0 |

**Mated with an ECP5 rev A socket upright:**
- pmoda[k] meets /PMOD(k+1) on every line each board uses;
- +3V3 meets AMOD-N's /PMOD_VCC.

The same plugs against the ECP5's rev B socket (pin k on pad 13-2k, which is to the spec) behave as in the spec-host
column. **A rev A plug and a rev B socket mate only with the plug turned over, and the reverse holds too.**

### What was covered

| item | count | detail |
|---|---|---|
| Pmod plugs | 8 (96 pads) | as above. AMOD-P has no 2x6 footprint. |
| matings | 80 | 8 plugs against 5 host types (spec, ECP5 J303, ECP5 J304, the Icepi copy, the Icepi original), each upright and turned over. |
| USB-C | 7 | HRO TYPE-C-31-M-12, KiCad footprint, on AMOD-A, B, C, M, IQ-MOD, PhMOD and RF-MOD:<br>- the tail row from the viewer's left is A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, A9/B4, A12/B1. This is the order of LCSC's land pattern for C165948 and of GCT's USB4105 drawing;<br>- A1 is at the end the front view puts it;<br>- VBUS is on A4, A9, B4, B9 and GND on A1, A12, B1, B12 and the shell;<br>- CC1 and CC2 each have their own 5.1k to GND;<br>- D+/D- are open: these are power-only ports.<br>All pass. |
| barrel jacks | 2 | AMOD-B J202 and AMOD-M J202, against XKB's DC-005-5A-2.0 drawing (`datasheets/DC-005-5A-2.0_C381116.pdf`, "PCB LAYOUT TOP VIEW", the materials table and the schematic box):<br>- the face sits on the east edge;<br>- pad 1 is 13.60 mm behind the face (the drawing's centre pin, 13.6), pad 2 is 7.60 (the sleeve, 7.7) and pad 3 is 10.60 (the switch, 10.6);<br>- slots 1 and 2 are on the side the drawing shows. The footprint is rotated from the drawing, not mirrored;<br>- the centre (pad 1) is /b2_VEXT or /m2_VEXT, and the sleeve and switch are GND. So the jack is **centre-positive**, as the silk "5-12V"/"5-16V" implies.<br>All pass. |
| SMA jacks | 210 | BWSMA-KE-Z001 vertical: the centre pad is the signal and the four legs are GND. Two exceptions, both intended by the design:<br>- AMOD-N J101: n1's SHORT calibration standard, centre to GND;<br>- AMOD-N J1002: n10's transformer output, with its shell on the floating ISO winding. |
| by reading, MEMORY | 9 | **AMOD-M J303**, JST PH 6-pin: M1, GND, encoder A, encoder B, encoder VCC, M2. This is the usual N20 gear-motor-with-encoder cable order. *Uncertain*: settle against the kit's cable before plugging it in.<br>**AMOD-M J403**, JST XH 4-pin stepper: A2, A1, B2, B1, one coil per adjacent pair. Check the motor's coils with an ohmmeter.<br>**AMOD-M J503**, servo: S, +, -, with power in the middle. A servo plugged in reversed swaps only signal and ground.<br>**AMOD-M J1102**, load cell: +5V, GND, S-, S+. This fits red/black/white/green if the cable is crimped in that order.<br>**AMOD-A J502**, HB100: VS, IF, GND, on jumper wires.<br>**AMOD-A J1102/J1103**, transducer sockets: pins 1 and 5 only.<br>**AMOD-A J1204**, MIC: pin 2 is GND.<br>**J102 "rails" on AMOD-A, B, C and M**: +5V, GND, -5V, GND, +3V3. A probe point, not a board-to-board header.<br>**KF301 screw terminals:** silk only. |

### Not checked, and why

- **The PZ254R-12-12P and HC-PM254 makers' drawings.** LCSC's file server refuses scripted downloads. The body side
  comes from LCSC's land patterns (read-only cache). The upper/lower row rule is the general one for right-angle
  2-row parts.
- **The motor, stepper, load-cell and HB100 cables.** These are bought parts with no drawing in the repository; the
  rows above are MEMORY.
- **Mechanics.** Whether a 100 mm board turned over clears the host's enclosure and parts.
- **The original Icepi adapter** belongs to another session. It was read once, during this run, for the mating table
  only.
