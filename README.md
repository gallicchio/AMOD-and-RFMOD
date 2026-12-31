<!-- panel -->
<table>
<tr>
<td align="center" valign="top" width="33%"><a href="#amod-p"><img src="docs/images/amod_p-render-iso.jpg" alt="AMOD-P, rendered: Filters, resonators, a quartz crystal, a delay line, LEDs"></a><br><b><a href="#amod-p">AMOD-P</a></b><br>Filters, resonators, a quartz crystal, a delay line, LEDs</td>
<td align="center" valign="top" width="33%"><a href="#amod-n"><img src="docs/images/amod_n-render-iso.jpg" alt="AMOD-N, rendered: Calibration standards, splitters, a stub, transformers, an attenuator"></a><br><b><a href="#amod-n">AMOD-N</a></b><br>Calibration standards, splitters, a stub, transformers, an attenuator</td>
<td align="center" valign="top" width="33%"><a href="#amod-a"><img src="docs/images/amod_a-render-iso.jpg" alt="AMOD-A, rendered: Amplifiers, a Doppler radar, a PLL, a mixer, ultrasound, audio"></a><br><b><a href="#amod-a">AMOD-A</a></b><br>Amplifiers, a Doppler radar, a PLL, a mixer, ultrasound, audio</td>
</tr>
<tr>
<td align="center" valign="top" width="33%"><a href="#amod-c"><img src="docs/images/amod_c-render-iso.jpg" alt="AMOD-C, rendered: Regulators, switched capacitors, the pieces of an ADC"></a><br><b><a href="#amod-c">AMOD-C</a></b><br>Regulators, switched capacitors, the pieces of an ADC</td>
<td align="center" valign="top" width="33%"><a href="#amod-m"><img src="docs/images/amod_m-render-iso.jpg" alt="AMOD-M, rendered: DC, stepper and servo motors, a buck stage, position sensors"></a><br><b><a href="#amod-m">AMOD-M</a></b><br>DC, stepper and servo motors, a buck stage, position sensors</td>
<td align="center" valign="top" width="33%"><a href="#amod-b"><img src="docs/images/amod_b-render-iso.jpg" alt="AMOD-B, rendered: A brushless motor with its encoder, currents and an IMU"></a><br><b><a href="#amod-b">AMOD-B</a></b><br>A brushless motor with its encoder, currents and an IMU</td>
</tr>
<tr>
<td align="center" valign="top" width="33%"><a href="#rf-mod"><img src="docs/images/rf_mod-render-iso.jpg" alt="RF-MOD, rendered: Mixers, an LNA, filters and synthesizers, 915 MHz and 2.4 GHz"></a><br><b><a href="#rf-mod">RF-MOD</a></b><br>Mixers, an LNA, filters and synthesizers, 915 MHz and 2.4 GHz</td>
<td align="center" valign="top" width="33%"><a href="#phmod"><img src="docs/images/phmod-render-iso.jpg" alt="PhMOD, rendered: Magnetic resonance, the ionosphere, coupled resonators, light"></a><br><b><a href="#phmod">PhMOD</a></b><br>Magnetic resonance, the ionosphere, coupled resonators, light</td>
<td align="center" valign="top" width="33%"><a href="#iq-mod"><img src="docs/images/iq_mod-render-iso.jpg" alt="IQ-MOD, rendered: An I/Q modulator and demodulator, 0.4-6 GHz, GNSS, ODMR"></a><br><b><a href="#iq-mod">IQ-MOD</a></b><br>An I/Q modulator and demodulator, 0.4-6 GHz, GNSS, ODMR</td>
</tr>
</table>
<!-- /panel -->

# AMOD and RF-MOD: a hundred circuits to measure, on nine boards

**Nine open-hardware boards for a physics or electronics teaching lab.**  Each 100 x 100 mm board holds 10 to 13 small
circuits, called **tiles**: a filter, an amplifier, a mixer, a motor drive, a radar.  Every tile has its own SMA jacks and
its name, levels and wiring printed on it.

You need something that makes a signal and something that reads one: an FPGA board with a DAC and an ADC, such as
[ECP5-2ADC-2DAC](https://github.com/gallicchio/ECP5-2ADC-2DAC) or an Icepi Zero with a converter module, or just a function
generator and an oscilloscope.  The boards go with the
[Icepi Zero DAC/ADC tutorials](https://github.com/gallicchio/icepi-zero-dac-adc).

(The pictures above are computer renderings of the design files.  Click one to go to that board.)

> [!WARNING]
> **These files are rev B.  The design passes its checks, but no rev B board has been built yet.**
> Only two boards exist so far, both the older rev A: AMOD-P, which has been measured, and AMOD-A, which has not been tested.
> If you have a rev A **AMOD-A**, read [this](#what-has-been-built) before you plug it into anything.

**On this page:** [How a tile works](#how-a-tile-works) | [Which board?](#which-board) | [Plugging things together](#plugging-things-together) |
[What has been built](#what-has-been-built) | [The boards, tile by tile](#the-boards-tile-by-tile) | [Get your own](#get-your-own) | [What is in this repository](#what-is-in-this-repository)

## How a tile works

<table><tr>
<td width="330" valign="top"><img src="docs/images/tiles/amod_a_a2.jpg" alt="Tile a2 of AMOD-A: an amplifier with an input jack at the top left, an output jack at the bottom right, and a slide switch" width="320"></td>
<td valign="top">

This is tile **a2** of AMOD-A, an amplifier.  Every tile is used the same way:

1. **Cable it.**  Signal source to **IN** (top left), **OUT** (bottom right) to the scope or ADC.  Ports are in capitals.
2. **Switch it on.**  A tile that needs power has a slide switch at its left edge: up is on.  Passive tiles have none.
3. **Measure**, and compare with the numbers printed on the tile and with its page in the board's handbook.

White lines on the board are the real wires under them.  The small metal bridges are test points for a probe.
**Turn the board over:** behind each tile are its limits, its load and often a small plot of what to expect.

An input is 50 ohm unless the jack says otherwise ("IN 10K").  An output marked **HIGH-Z** must see a high impedance, not 50 ohm.

</td></tr></table>

## Which board?

Start with **AMOD-P**: it needs no power, and there is nothing to set up.  Then take the
board for what you want to learn.

<!-- chooser -->
| board | take it for | tiles | power | tiles that use the Pmod plug | parts, one board |
|---|---|---|---|---|---|
| [**AMOD&#8209;P**](#amod-p) | the first measurements: Bode plots, step responses, resonance and Q | 13 | none: every part is passive | no plug | $17 |
| [**AMOD&#8209;N**](#amod-n) | learning to calibrate, and what a network analyzer does | 11 | none; two tiles use the Pmod's 3.3 V | 1: n8 | $38 |
| [**AMOD&#8209;A**](#amod-a) | circuits that amplify, mix, lock, and sense the room | 12 | USB-C, 5 V | 4: a6, a8, a11, a12 | $50 |
| [**AMOD&#8209;C**](#amod-c) | how analog becomes digital, and how supplies are made | 12 | USB-C, 5 V | 6: c3, c4, c5, c6, c7, c8 | $44 |
| [**AMOD&#8209;M**](#amod-m) | feedback control of something that moves | 11 | USB-C, 5 V, and a motor supply | 2: m3, m4 | $40 |
| [**AMOD&#8209;B**](#amod-b) | field-oriented control, one measurement at a time | 12 | USB-C, 5 V, and a 5-12 V motor supply | 3: b3, b5, b6 | $43 |
| [**RF&#8209;MOD**](#rf-mod) | radio links and radar at 915 MHz and 2.4 GHz | 10 | USB-C, 5 V | 2: r10, r13 | $67 |
| [**PhMOD**](#phmod) | physics experiments at 1-30 MHz, VLF and with a laser diode | 10 | USB-C, 5 V | 4: h2, h4, h9, h10 | $74 |
| [**IQ&#8209;MOD**](#iq-mod) | coherent I/Q radio and microwave physics | 11 | USB-C, 5.1 V (a Raspberry Pi supply) | 3: q3, q7, q11 | $101 |
<!-- /chooser -->

"Parts" is what the components of one assembled board cost at JLCPCB on the day they were checked.  The bare board, assembly
and shipping come on top.  Cables, supplies, motors and antennas are listed with links and prices in [KIT.md](docs/KIT.md).

## Plugging things together

**Signals** go over SMA cables.  Any tile can be cabled to any other, on the same board or another one.

**Power** comes in on each board's own USB-C socket: a plain 5 V, 3 A supply.  The boards do not negotiate for more.  IQ-MOD
wants 5.1 V, which a Raspberry Pi supply gives.  AMOD-P and AMOD-N need none.  The two motor boards also take a motor supply on a barrel jack.

**Digital lines** go over a 12-pin [Pmod](https://digilent.com/reference/pmod/start) plug at the bottom left corner, on every
board but AMOD-P.  Only the tiles listed above use it.  It follows Digilent's specification pin by pin: eight 3.3 V lines, ground
and 3.3 V.  It goes in component side up.

| host | does a tile board fit? |
|---|---|
| any standard 12-pin Pmod host | yes |
| ECP5-2ADC-2DAC **rev B**, sockets J303 and J304 | yes |
| Icepi Zero with [this Pmod adapter](icepi_adapter/README.md) (drawn, not built yet) | yes; its socket sits about 11 mm higher, so raise the tile board or use a Pmod cable |
| ECP5-2ADC-2DAC **rev A** | **No, never.**  Its sockets are mirrored: 3.3 V and ground would land on signal lines |

<img src="docs/images/plugged-in.jpg" alt="Rendered: the AMOD-A tile board plugged into socket J303 of an ECP5-2ADC-2DAC rev B board, side by side" width="80%">

*AMOD-A plugged into J303 of ECP5-2ADC-2DAC rev B (rendered).*

On ECP5-2ADC-2DAC rev B, a tile board in **J303** leaves J304 free for an ordinary Pmod module.  A tile board in J304 covers J303.
For two tile boards at once, put one of them on a 12-pin Pmod cable.

## What has been built

| | made | tested |
|---|---|---|
| rev A of AMOD-P | yes, two of them in use | yes, p1 to p12.  p13 has not been: it needs a coil |
| rev A of AMOD-A | yes | no.  Its plug is mirrored: it fits only an ECP5-2ADC-2DAC **rev A**.  Its mixer (a9) and its microphone amplifier (in a12) cannot work as built.  See [`revA/`](revA/README.md) |
| rev B of all nine boards: these files | **not yet** | by calculation, simulation and design checks only |

<img src="docs/images/photos/amod_p_revA_bench.jpg" alt="A photograph: the rev A AMOD-P board on a bench, two SMA cables to an ECP5-2ADC-2DAC board" width="70%">

*A real photograph: a rev A AMOD-P (left) being measured by ECP5-2ADC-2DAC, 2026-11-18.*

**What changed in rev B:**

- **Every Pmod plug follows the standard**, at the same place on all eight boards that have one.
- **AMOD-P shows measured numbers.**  Its band-pass, p7, lost 5 to 7 dB on the bench and has new coils (1.3 dB calculated).  p12 lights its four LEDs
  in order on one ramp.
- **AMOD-A's mixer and microphone amplifier are mended** (rev A's could not work), and its -5 V supply gives 200 mA in place of 40.
- **The motor and coil drivers can run from USB alone**, just.
- **PhMOD's laser is dark** unless the FPGA drives its line high.
- **Every input or output that is not 50 ohm says so** beside its jack.
- **Parts that had sold out are replaced.**  One could not be: IQ-MOD's ADL5380 has to be ordered ahead.

The full list, with the reason for each change, is [`bringup/REVB.md`](bringup/REVB.md).

## The boards, tile by tile

A row for each tile.  The tile's number links to its page in the handbook: how to cable it, what to expect, its limits, experiments,
circuit and parts.  Click a picture to enlarge it.

<!-- board:amod_p -->
<a id="amod-p"></a>

### AMOD-P: the passive board

<a href="docs/images/amod_p-render-top.jpg"><img src="docs/images/amod_p-render-top.jpg" alt="AMOD-P, the front, rendered" width="49%"></a> <a href="docs/images/amod_p-render-bottom.jpg"><img src="docs/images/amod_p-render-bottom.jpg" alt="AMOD-P, the back, rendered" width="49%"></a>

**[AMOD-P handbook](docs/HANDBOOK_amod_p.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**p1**](docs/HANDBOOK_amod_p.md#p1) pi pad | Divides the voltage by 10 (-20 dB) and looks like 50 ohm from both ports. | 61.9 / 249 / 61.9 ohm pi; -20.0 dB; DC to well past 30 MHz. |
| [**p2**](docs/HANDBOOK_amod_p.md#p2) RC low-pass | A first-order RC low-pass: passes below 159 kHz and falls 20 dB per decade above. | 1 k and 1 nF; -3 dB at 159 kHz; time constant 1 us. |
| [**p3**](docs/HANDBOOK_amod_p.md#p3) RC high-pass | A first-order RC high-pass, the mirror image of p2. | 1 nF and 1 k; -3 dB at 159 kHz; +20 dB per decade below. |
| [**p4**](docs/HANDBOOK_amod_p.md#p4) series RLC | A series 100 uH and 220 pF resonator between 50 ohm ports: a band-pass peak that the DIP switch moves. | 1.07 MHz with both switches off, 0.98 (way 1, +47 pF), 0.89 (way 2, +100 pF), 0.83 (both); Q 5.4 (measured on rev A). |
| [**p5**](docs/HANDBOOK_amod_p.md#p5) LC low-pass | A 5th-order Butterworth LC low-pass at 9 MHz: the anti-alias filter for a 25 MS/s ADC, or the smoothing filter after a DAC. | -3 dB at 8.6 MHz, -30 dB at 18 MHz, -0.5 dB at DC; 50 ohm in and out. |
| [**p6**](docs/HANDBOOK_amod_p.md#p6) LC low-pass | A 3rd-order LC low-pass at 115 kHz: turns a one-bit (delta-sigma or PWM) stream into a tone. | 2 x 10 nF, 150 uH, 2 x 10 nF (C0G); -3 dB at 115 kHz and -0.5 dB at DC (measured on rev A; the coil has 6.1 ohm); 50 ohm. |
| [**p7**](docs/HANDBOOK_amod_p.md#p7) band-pass | A 3rd-order LC band-pass, 4.7-7.5 MHz: the band round the tutorial's 6.25 MHz digital-communications carrier. | -1.3 dB at 6.3 MHz, 3 dB below that at 4.7 and 7.5 MHz; 50 ohm (calculated: rev B's coils are new; rev A's lost 5 to 7 dB). |
| [**p8**](docs/HANDBOOK_amod_p.md#p8) quartz crystal | A 4 MHz quartz crystal in series between the jacks: a very sharp pass at its series resonance and a notch at its parallel resonance 4.6 kHz above. | f_s near 4.000 MHz (-4 dB, 65 Hz wide between 50 ohm ports); f_p 4.6 kHz higher; Q 180,000, C_m 4.3 fF, R_m 52 ohm, C_0 1.9 pF (measured on rev A). |
| [**p9**](docs/HANDBOOK_amod_p.md#p9) ceramic res. | A "455 kHz" ceramic resonator in series: a pass at 437 kHz and a notch at 460; the AM superhet's IF element. | Pass at 437 kHz (-0.8 dB), notch at 460 kHz; Q 1200 to 1900, between p4's coil (30) and p8's quartz (180,000); C_m 27 pF, L_m 4.9 mH, C_0 257 pF (measured on rev A). |
| [**p10**](docs/HANDBOOK_amod_p.md#p10) clipper | 1 k in series and a 1N4148 diode each way to ground: clips any signal to about +-0.6 V. | Clips at +-0.6 V; a 1 k source. |
| [**p11**](docs/HANDBOOK_amod_p.md#p11) delay line | A 420 ns, 50 ohm delay line made of 20 LC sections, with taps every 105 ns: 275 feet of RG-58 on a board. | 421 ns, -0.5 dB at DC, -3 dB at 6.2 MHz (measured on rev A); Z0 54 ohm, 21 ns a section, cut-off 15 MHz; taps through 470 ohm. |
| [**p12**](docs/HANDBOOK_amod_p.md#p12) LEDs | Four LEDs (red, yellow, green, blue), each behind its own 1 k and its own way of the DIP switch: a rising ramp lights them in order, and the voltage where each starts to glow gives Planck's constant. | 630, 596, 525 and 469 nm (DIP ways 1-4); 1 k in series with each; IN 0-5 V, 5 mA with all four on at 3.9 V. |
| [**p13**](docs/HANDBOOK_amod_p.md#p13) AM loopstick | An AM-band antenna: a ferrite-rod coil screwed into the terminal, tuned by four switched capacitors or an external tuning capacitor on VAR C, its tap on the jack. | With a 330 uH coil: 1.28 MHz (47 pF) down to 0.40 MHz (470 pF), and the sums between; the kit's 240 uH coil tunes about 17 % higher. |

<!-- /board:amod_p -->

<!-- board:amod_n -->
<a id="amod-n"></a>

### AMOD-N: the second passive board

<a href="docs/images/amod_n-render-top.jpg"><img src="docs/images/amod_n-render-top.jpg" alt="AMOD-N, the front, rendered" width="49%"></a> <a href="docs/images/amod_n-render-bottom.jpg"><img src="docs/images/amod_n-render-bottom.jpg" alt="AMOD-N, the back, rendered" width="49%"></a>

**[AMOD-N handbook](docs/HANDBOOK_amod_n.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**n1**](docs/HANDBOOK_amod_n.md#n1) calibration | Calibration standards for a network analyzer, on the board: a short and an open at the jacks' pins, a 50 ohm load, a 25 ohm check standard and a thru. | SHORT: the centre pin poured to ground all round.  OPEN: the bare pin.  LOAD: 2 x 100 ohm at the end of 4 mm of 50 ohm line.  25 OHM: 2 x 49.9 ohm (VSWR 2, \|Gamma\| 1/3, 9.5 dB return loss).  THRU: 19.8 mm of 50 ohm coplanar line, about 115 ps. |
| [**n2**](docs/HANDBOOK_amod_n.md#n2) resistive splitter | A resistive power splitter: three 16.9 ohm in a star, every port 50 ohm, 6 dB from any port to either other, from DC to 6 GHz. | 3 x 16.9 ohm (50 / 3); -6.0 dB each way; DC-6 GHz; OUT 1 and OUT 2 on lines of equal length. |
| [**n3**](docs/HANDBOOK_amod_n.md#n3) transformer splitter | A transformer power splitter (and combiner): half the power to each port, 3 dB, with the two ports isolated from each other, 5 MHz-1 GHz. | 3.1-3.7 dB from SUM to each port; 21-32 dB between port 1 and port 2; 5 MHz-1 GHz (the datasheet's typical data; at worst 4.4 dB and 16 dB).  Outside the chip, as it asks: 100 ohm across the two ports, which takes the difference between them, and 1.5 pF from each of the joined pins 2 and 5 to ground. |
| [**n4**](docs/HANDBOOK_amod_n.md#n4) quarter-wave stub | A quarter-wave open stub hanging off a 50 ohm line: at 2.45 GHz it is a short circuit at the junction, so the line has a notch there. | 17.3 mm of 50 ohm coplanar waveguide, open at its end; a notch near 2.45 GHz and 7.35 GHz; the line passes at DC and 4.9 GHz. |
| [**n5**](docs/HANDBOOK_amod_n.md#n5) low-pass | A low-pass filter: passes DC to 1 GHz, stops 1.9-5 GHz, so a 915 MHz synthesizer's harmonics are gone. | 0.3 dB at 500 MHz, 0.8 dB at 1 GHz, 3 dB at 1.3 GHz, 26 dB at 1.5 GHz, 30 dB from 1.9 to 5 GHz (the datasheet). |
| [**n6**](docs/HANDBOOK_amod_n.md#n6) detector | A diode detector: RF power in, DC out.  Two zero-bias Schottky diodes as a voltage doubler, square-law at low power and linear at high. | 51 ohm across IN; 10 nF in; a SMS7630-005LF pair as a doubler; 100 pF and 100 k on OUT (about 1 us); 10 MHz-6 GHz; OUT 1.7 mV at -30 dBm, 15 mV at -20, 0.11 V at -10 and 0.5 V at 0 dBm (computed from the datasheet's diode model); square law below about -20 dBm. |
| [**n7**](docs/HANDBOOK_amod_n.md#n7) bias-T | A bias-T: puts DC from a bench supply onto an RF line and keeps it off the RF side. | 100 nF in series; 27 nH + 330 nH + 10 uH from the DC loop to RF+DC; 100 nF across the DC; about 2 MHz-3 GHz; up to 100 mA and 16 V. |
| [**n8**](docs/HANDBOOK_amod_n.md#n8) step attenuator | A digital step attenuator: 0 to 31.75 dB in 0.25 dB steps from 9 kHz to 6 GHz, set by hand on an 8-way switch or by the FPGA over three Pmod lines. | 7 bits, 0-31.75 dB in 0.25 dB; 1.5-2.8 dB of loss at 0 dB.  By hand: switch way 1 (SPI) off, ways 2-8 the bits 0.25, 0.5, 1, 2, 4, 8 and 16 dB (on = that much more), the chip's direct parallel mode.  By the FPGA: ways 2-8 off, way 1 on; SDATA on IO2, SCLK on IO3, LE on IO4, 8 bits (bit 7 = 0, then 4 x dB), least significant first.  100 k holds SDATA and SCLK low and LE high while the FPGA's pins float.  3.3 V and 150 uA from the Pmod either way.  Pmod: IO2, IO3, IO4. |
| [**n9**](docs/HANDBOOK_amod_n.md#n9) oscillator | An oscillator made of one transistor and a tank, tunable by a voltage and lockable to an outside tone. | A Clapp (series-tuned Colpitts) on an MMBT3904 at about 1.5 mA; 10 uH and a BB133 varactor; 9.1-10.6 MHz for TUNE from -2 to +2 V (9.8 MHz at 0 V or with TUNE open: 1 k to ground); about -22 dBm into 50 ohm; the Pmod's 3.3 V, switched. |
| [**n10**](docs/HANDBOOK_amod_n.md#n10) 1:1 transformer | A 1:1 transformer whose OUT jack floats: a balun for a dipole, and a break in a ground loop. | 0.4-500 MHz; 0.3 dB of loss at 10 MHz, 0.5 dB at 100 MHz, 1.8 dB at 500 MHz (the datasheet); OUT's four legs on an island with no ground within 5.6 mm on any layer. |
| [**n11**](docs/HANDBOOK_amod_n.md#n11) 1:4 transformer | A 1:4 transformer: OUT's impedance is four times IN's and its voltage twice; a DIP switch puts a known load on OUT. | 3-800 MHz; 0.8 dB mid-band, 1.1 dB at 3 MHz, 2.2 dB at 800 MHz (the datasheet); switch 1: 200 ohm across OUT (IN reads 50); switch 2: 49.9 ohm (IN reads 12.5). |

<!-- /board:amod_n -->

<!-- board:amod_a -->
<a id="amod-a"></a>

### AMOD-A: the active board

<a href="docs/images/amod_a-render-top.jpg"><img src="docs/images/amod_a-render-top.jpg" alt="AMOD-A, the front, rendered" width="49%"></a> <a href="docs/images/amod_a-render-bottom.jpg"><img src="docs/images/amod_a-render-bottom.jpg" alt="AMOD-A, the back, rendered" width="49%"></a>

**[AMOD-A handbook](docs/HANDBOOK_amod_a.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**a1**](docs/HANDBOOK_amod_a.md#a1) power | Power: 5 V from USB-C, and -5 V and 3.3 V made from it; a socket carries the rails to a breadboard. | +5 V up to 1.5 A, -5 V at 200 mA, +3.3 V at 300 mA; green LED 5 V, red LED -5 V. |
| [**a2**](docs/HANDBOOK_amod_a.md#a2) x10 | An op-amp gain block: x10 (20 dB) to 7 MHz, with a 50 ohm input. | x10 into a high impedance (x5 into 50 ohm); -3 dB at 7 MHz; IN up to +-0.4 V for +-4 V out. |
| [**a3**](docs/HANDBOOK_amod_a.md#a3) x100 | The same op-amp stage at x100 (40 dB), to 0.7 MHz. | x100; -3 dB at 0.7 MHz; IN up to +-40 mV. |
| [**a4**](docs/HANDBOOK_amod_a.md#a4) LNA | An HF low-noise amplifier: x100 (40 dB) flat from 1 to 30 MHz, about 3 dB noise figure from 50 ohm. | x101; flat 1-30 MHz (-3 dB near 39 MHz); 0.85 nV/rtHz. |
| [**a5**](docs/HANDBOOK_amod_a.md#a5) Doppler | A socket and amplifier for an HB100 10.525 GHz Doppler radar module: the beat between what it sends and what comes back, x101. | 70 Hz per m/s of speed toward or away (19.4 Hz per km/h); x101 to OUT. |
| [**a6**](docs/HANDBOOK_amod_a.md#a6) 1-bit ADC | A one-bit (delta-sigma) ADC made of a comparator and an RC integrator, with the FPGA as the flip-flop: an ADC from one Pmod input and one Pmod output. | IN 0-3.3 V (or +-1.5 V AC-coupled), 10 k input; integrator 10 k / 10 nF; clock the loop at 1-10 MHz.  Pmod: IO7, IO8. |
| [**a7**](docs/HANDBOOK_amod_a.md#a7) PLL 4046 | A 74HC4046 phase-locked loop: its VCO locks to a 50-200 kHz signal on IN. | VCO near 100 kHz (10 k, 1 nF); phase comparator 2 with a 10 k / 100 nF lag filter; VCO OUT 5 V CMOS through 470 ohm; IN is about 200 k behind 100 nF. |
| [**a8**](docs/HANDBOOK_amod_a.md#a8) heat | A 0.83 W heater (two 15 ohm resistors) switched from a Pmod line, with a temperature sensor beside it: a thermal plant to control. | 30 ohm, 170 mA, 0.83 W while Pmod IO6 is high; TEMP OUT 10 mV/K + 500 mV (750 mV at 25 C).  Pmod: IO6. |
| [**a9**](docs/HANDBOOK_amod_a.md#a9) mixer | A Gilbert-cell double-balanced mixer (MC1496): IF OUT is RF times LO, the sum and difference frequencies. | RF and LO +-0.3 V into 51 ohm; 1 k emitter degeneration, 1 mA a side; IF OUT single-ended from a 1 k load; each sideband 0.6 of RF's voltage at 0.3 V of LO (calculated). |
| [**a10**](docs/HANDBOOK_amod_a.md#a10) impedance | Measures a part's impedance and I-V curve: drives it through a known resistor and reads the voltage on both sides. | DRIVE IN x2 is node S; the DIP picks R = 47, 470, 4.7 k or 47 k from S to X; the part goes from X (the DUT jack) to ground; S OUT and X OUT give half of each node into 50 ohm; Z = R X / (S - X); +-4 V, up to 40 mA. |
| [**a11**](docs/HANDBOOK_amod_a.md#a11) ultrasound | 40 kHz ultrasound: an H-bridge drives the transmitter from two Pmod lines, and the receiver's signal comes out x100. | TX gets 10 V p-p from Pmod IO3 (the bridge's IN1) and IO4 (IN2) in antiphase; RX x100 behind a 4 kHz high-pass; 5.8 us per mm there and back.  The slide switch's 5 V powers the two amplifiers: the TX H-bridge (each end of the transducer swings 0-5 V, in antiphase) and the RX op amp's positive rail (its negative rail is the board's -5 V).  Pmod: IO3, IO4. |
| [**a12**](docs/HANDBOOK_amod_a.md#a12) audio | Audio: a 2.5 W class-D amplifier into a speaker, fed from a DAC or a one-bit Pmod stream, and an electret microphone amplified x100. | Up to 2.5 W into 4 ohm (about 1.5 W into 8); SPEAKER IN +-1 V, AC-coupled, about 5 k; the one-bit stream on Pmod IO2 through 10 k / 10 nF and 1 uF; MIC OUT x100.  Pmod: IO2. |

<!-- /board:amod_a -->

<!-- board:amod_c -->
<a id="amod-c"></a>

### AMOD-C: the conversion board

<a href="docs/images/amod_c-render-top.jpg"><img src="docs/images/amod_c-render-top.jpg" alt="AMOD-C, the front, rendered" width="49%"></a> <a href="docs/images/amod_c-render-bottom.jpg"><img src="docs/images/amod_c-render-bottom.jpg" alt="AMOD-C, the back, rendered" width="49%"></a>

**[AMOD-C handbook](docs/HANDBOOK_amod_c.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**c1**](docs/HANDBOOK_amod_c.md#c1) power | Power: 5 V from USB-C, and -5 V and 3.3 V made from it; a socket carries the rails to a breadboard (AMOD-A's a1). | +5 V up to 1.5 A, -5 V at 200 mA, +3.3 V at 300 mA; green LED 5 V, red LED -5 V. |
| [**c2**](docs/HANDBOOK_amod_c.md#c2) regulators | A buck converter, an LDO after it and an electronic load: the ripple before and after the LDO, load steps, dropout. | Buck: 3.6 V at 1.5 MHz from the switched 5 V, 2.2 uH, 10 uF in and out; TRIM through 100 k into its feedback node: OUT = 4.2 V - TRIM (open: 3.6 V).  LDO: 3.3 V, about 40 dB of rejection at 1.5 MHz.  Load: 100 mA per volt on LOAD (terminated in 49.9 ohm), from the LDO's output through an AO3400A and 10 ohm.  BUCK~ and LDO~ are the two outputs AC-coupled through 1 uF and 49.9 ohm. |
| [**c3**](docs/HANDBOOK_amod_c.md#c3) charge pump | A charge pump the FPGA clocks: -5 V from +5 V, whose output resistance is 1 / (f C). | ICL7660A from the switched 5 V, OSC driven from Pmod IO6 through a 5 V buffer and 1 k (the pump runs at half IO6's frequency); 1 uF flying, 1 uF out, 1 k of load; CAP (the flying capacitor's top, 0-5 V) and OUT (about -5 V) each through 47 k / 10 k, so /5.7.  Pmod: IO6. |
| [**c4**](docs/HANDBOOK_amod_c.md#c4) SC filter | A switched-capacitor filter: a 5th-order Butterworth low-pass whose corner is the FPGA's clock divided by 100. | fc = fCLK / 100, up to 15 kHz (1.5 MHz on IO3, through a 5 V buffer); IN terminated in 49.9 ohm and AC-coupled (1 uF, 100 k: 1.6 Hz); OUT AC-coupled through 1 uF and 49.9 ohm; 5 V from the switch.  Pmod: IO3. |
| [**c5**](docs/HANDBOOK_amod_c.md#c5) SC integrator | A resistor made of a switch and a capacitor, in an integrator: R = 1 / (f C), set by the FPGA's two phases. | 1 nF switched between IN and ground (phi1, Pmod IO4) and between ground and the summing node (phi2, IO8): the parasitic-insensitive integrator; R = 1 M at 1 kHz, 1 k at 1 MHz.  OPA810 with 10 nF (C0G) and 1 M across it; IN terminated in 49.9 ohm, OUT through 49.9 ohm.  The phases set the sign: taking turns, OUT = +(1 / R C) x the integral of IN; the same phase on both lines, -(1 / R C).  The switch is a CD74HC4053 on the board's 3.3 V and -5 V, about 45 ohm.  Pmod: IO4, IO8. |
| [**c6**](docs/HANDBOOK_amod_c.md#c6) delta-sigma | A second-order delta-sigma modulator with its insides on jacks: a one-bit stream whose density follows IN. | Two integrators (10 k into 220 pF, 6.8 k into 680 pF) on a 1.65 V virtual ground (the 3.3 V rail halved by 0.1 % resistors); the one-bit DACs switch 10 k between 3.3 V and ground; a TLV3501 and a 74LVC1G79 clocked from Pmod IO1 (about 1 MHz) put the bit on IO7 (through 1 k).  Full scale +-1.65 V; INT1 and INT2 through 3.3 k / 1 k (about a quarter, offset 0.38 V).  Pmod: IO1, IO7. |
| [**c7**](docs/HANDBOOK_amod_c.md#c7) track and hold | A track-and-hold: OUT follows IN while Pmod IO5 is high and holds when it falls. | A CD74HC4053 switch (45 ohm typical, on the board's 3.3 V and -5 V), 1 nF C0G and an OPA810 follower: tau about 70 ns, 0.5 us to 0.1 %; droop 1 mV/ms for each nA the switch leaks; IN terminated in 49.9 ohm, OUT through 49.9 ohm.  Pmod: IO5. |
| [**c8**](docs/HANDBOOK_amod_c.md#c8) comparator | A comparator for a successive-approximation or tracking ADC whose DAC is the host's. | TLV3201 (40 ns, 1.2 mV of hysteresis) on the 3.3 V rail; IN and DAC each averaged with the rail through matched 0.1 % 10 k, so the comparison is unchanged; BIT on Pmod IO2 (high: IN above DAC).  Pmod: IO2. |
| [**c9**](docs/HANDBOOK_amod_c.md#c9) differential pair | A differential pair on a current mirror: OUT is tanh of the input difference, linear near balance. | A matched NPN pair on a 1 mA tail (an MMBT3904 with -3.4 V on its base), a matched PNP pair as the mirror, an OPA810 transimpedance (1 k) on the output node: OUT = -1 k x (Ic1 - Ic2), +-1 V; gm = Itail / (4 VT), about 10 mS.  IN+ and IN- terminated in 49.9 ohm. |
| [**c10**](docs/HANDBOOK_amod_c.md#c10) cascode | Common emitter against cascode on one transistor pair: the Miller effect, switched by a jumper. | Q1 at about 1.4 mA, 100 ohm in its emitter, 1 k collector load; Q2 its cascode (base at 2.4 V); Q3 an emitter follower into 1 uF and 51 ohm; IN terminated, AC-coupled and through 2.2 k.  Gain about -8 at Q1's collector, -6 from IN, -3 into 50 ohm. |
| [**c11**](docs/HANDBOOK_amod_c.md#c11) 555 | A 555 as a voltage-controlled oscillator: CV moves its thresholds and so its frequency. | TLC555 astable from the switched 5 V, 1 k and 10 k with 10 nF C0G: 6.8 kHz with CV open or at 0 V, 8.1 kHz at -2 V, 5.5 kHz at +2 V (about -0.65 kHz per volt); CV is 1 k to ground and 20 k into the control pin, with 10 k from there to the supply; OUT through 3.9 k / 1 k (about 1 V). |
| [**c12**](docs/HANDBOOK_amod_c.md#c12) rectifier | A precision full-wave rectifier: OUT = \|IN\|, with no diode drop. | An OPA2197 inverts IN through two Schottky diodes so its node X is -IN for positive inputs and 0 for negative ones; the second half sums -(IN + 2 X); IN terminated in 49.9 ohm, OUT through 49.9 ohm. |

<!-- /board:amod_c -->

<!-- board:amod_m -->
<a id="amod-m"></a>

### AMOD-M: the motor board

<a href="docs/images/amod_m-render-top.jpg"><img src="docs/images/amod_m-render-top.jpg" alt="AMOD-M, the front, rendered" width="49%"></a> <a href="docs/images/amod_m-render-bottom.jpg"><img src="docs/images/amod_m-render-bottom.jpg" alt="AMOD-M, the back, rendered" width="49%"></a>

**[AMOD-M handbook](docs/HANDBOOK_amod_m.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**m1**](docs/HANDBOOK_amod_m.md#m1) power | Power: 5 V from USB-C, and -5 V and 3.3 V made from it; a socket carries the rails to a breadboard (AMOD-A's a1). | +5 V up to 1.5 A, -5 V at 200 mA, +3.3 V at 300 mA; green LED 5 V, red LED -5 V. |
| [**m2**](docs/HANDBOOK_amod_m.md#m2) motor supply | The motor supply VMOT: a barrel jack (5-16 V) through a Schottky, or USB's 5 V through an ideal diode; its voltage / 16 on a jack. | DC-005 5.5 / 2.1 mm jack, centre positive; an SS34 (3 A) into VMOT, about 0.4 V down; USB's 5 V through an LM74700 and an IRLML0030 (20 mV, then 27 mohm), which switches off within a microsecond when VMOT is higher; SMBJ16A (clamps near 26 V) and 220 uF on VMOT soak up a motor's braking energy (neither diode lets it back to a supply); green LED; VM = VMOT / 16 (15 k / 1 k) through 49.9 ohm. |
| [**m3**](docs/HANDBOOK_amod_m.md#m3) DC motor | A brushed DC motor with its encoder: drive, brake or coast from two FPGA lines; its current and its terminal voltage on jacks. | DRV8251A (4.1 A H-bridge) from VMOT: IN1 on Pmod IO7, IN2 on IO1 (both low: coast, then sleep after 1 ms).  Current limit 2 A (VREF 2.0 V from the switched 5 V, 620 ohm on IPROPI); I = the motor's current, 0.98 V/A, buffered by an OPA2171 through 49.9 ohm; V = (M1 - M2) / 13 through 49.9 ohm.  JST PH 6-way: 1 M1, 2 GND, 3 encoder A (IO5), 4 encoder B (IO6), each with 10 k up to that 3.3 V and 1 k in series, 5 3.3 V (its own TPS7A2033), 6 M2.  Pmod: IO1, IO5, IO6, IO7. |
| [**m4**](docs/HANDBOOK_amod_m.md#m4) stepper | A bipolar stepper: two DRV8251A from four FPGA lines; each coil's current on a jack. | Coil A IN1 on Pmod IO2, IN2 on IO3; coil B IN1 on IO4, IN2 on IO8 (each pulled down: both low is coast).  VREF 1.0 V: 1 A per coil, and the tile's switch takes the limit to zero; IA, IB = each coil's current through 10 k (0.98 V/A; HIGH-Z on the board: read them at high impedance).  JST XH 4-way: 1 A+, 2 A-, 3 B+, 4 B- (each driver's OUT2 on its coil's + pin: a stepper does not notice).  Pmod: IO2, IO3, IO4, IO8. |
| [**m5**](docs/HANDBOOK_amod_m.md#m5) servo | A hobby servo: a DAC's pulse squared to 5 V for the servo, and the servo's supply current on a jack. | CMD (0 / +1 V, terminated in 49.9 ohm) through 10 k into a TLV3501 (threshold 0.49 V) on the switched 5 V; 3-pin header S, +5 V, GND (top to bottom); the servo's ground returns through 0.05 ohm, read by an INA181A1 (x20): I = 1 V/A through 49.9 ohm. |
| [**m6**](docs/HANDBOOK_amod_m.md#m6) solenoid | A solenoid's low-side switch with its flyback chosen by a jumper: a diode, a 24 V TVS, or the FET's own avalanche. | CMD (0 / +1 V, 49.9 ohm) through a TLV3501 into an NCE6020AK's gate (60 V, 20 A; 100 k holds it off); the coil on a screw terminal from VMOT.  Jumper on the 1 x 3 header: 1-2 a B5819W from the drain to VMOT (slow decay), 2-3 an SMAJ24A from the drain to ground (the drain clamps near 30 V: fast decay), none: the FET avalanches near 70 V.  I = the coil current, 1 V/A (0.05 ohm and an INA181A1); VD = the drain / 52 (5.1 k / 100 ohm) through 49.9 ohm. |
| [**m7**](docs/HANDBOOK_amod_m.md#m7) linear amp | A DC-coupled bridge amplifier from VMOT: the load sees 4 x IN, both ways; its current on a jack. | TCA0372 (two 1 A power op amps): side A = VMOT / 2 - 2 IN, side B = VMOT / 2 + 2 IN, so the load sees 4 x IN; one chain (2 x 15 k, 20 k, 10 k) sets both references from VMOT.  IN +-1 V, terminated in 49.9 ohm.  The load's current through 0.1 ohm in series, an INA181A1 about 2.5 V and an OPA810 difference amplifier: I = 1 V/A, +-1.2 A, through 49.9 ohm.  The load on a screw terminal in the right margin. |
| [**m8**](docs/HANDBOOK_amod_m.md#m8) buck stage | A synchronous buck's power stage: the FPGA's PWM (through a DAC) in, the output and the inductor current out. | PWM (0 / +1 V, 49.9 ohm) squared by a TLV3501 on +5 V into a TPS28225 (adaptive dead time, its own bootstrap diode; EN from the tile's switch) driving two AO3400A from VMOT (22 uF beside them); 47 uH (SWPA6045, 1.2 A) into 2 x 22 uF; output on a screw terminal.  I = the inductor current through 0.05 ohm and an INA181A1: 1 V/A, one way; VO / 16 (15 k / 1 k) through 49.9 ohm. |
| [**m9**](docs/HANDBOOK_amod_m.md#m9) hall | A linear hall sensor for a magnet's distance (a maglev's gap, a position loop's sensor). | DRV5055A3 (25 mV/mT about half its 5 V supply, +-85 mT) in the top-left corner; an OPA810 on +-5 V subtracts the half (ratiometric) and scales by 0.39: OUT = 9.75 mV/mT, +-0.83 V, about 20 kHz, through 49.9 ohm. |
| [**m10**](docs/HANDBOOK_amod_m.md#m10) optical | A reflective optical sensor: distance in the first millimetres, a mark on a wheel, an edge. | QRE1113GR (an IR LED at 21 mA and a phototransistor side by side) in the top-left corner; an OPA810 holds the collector at 0 V: OUT = 1 k x the collector current (0.1-0.9 V with white paper 1 mm above), 100 pF across, through 49.9 ohm. |
| [**m11**](docs/HANDBOOK_amod_m.md#m11) load cell | A load cell's amplifier: a 4-wire bridge excited from 5 V, read at a gain of 202. | INA128 on +-5 V at G = 1 + 50 k / 249 = 202, REF on ground, OUT through 49.9 ohm; 2 x 1 k and 10 nF at its inputs pass about 5 kHz; the bridge on a JST XH 4-way: 1 E+ red, 2 E- black, 3 S- white, 4 S+ green; always on (no switch: the bridge draws 5 mA). |

<!-- /board:amod_m -->

<!-- board:amod_b -->
<a id="amod-b"></a>

### AMOD-B: the brushless board

<a href="docs/images/amod_b-render-top.jpg"><img src="docs/images/amod_b-render-top.jpg" alt="AMOD-B, the front, rendered" width="49%"></a> <a href="docs/images/amod_b-render-bottom.jpg"><img src="docs/images/amod_b-render-bottom.jpg" alt="AMOD-B, the back, rendered" width="49%"></a>

**[AMOD-B handbook](docs/HANDBOOK_amod_b.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**b1**](docs/HANDBOOK_amod_b.md#b1) power | Power: 5 V from USB-C, and -5 V and 3.3 V made from it; a socket carries the rails to a breadboard (AMOD-A's a1). | +5 V up to 1.5 A, -5 V at 200 mA, +3.3 V at 300 mA; green LED 5 V, red LED -5 V. |
| [**b2**](docs/HANDBOOK_amod_b.md#b2) motor supply | The motor supply VMOT: a barrel jack (5-12 V) or USB's 5 V, each through a Schottky; its voltage / 16 on a jack. | DC-005 5.5 / 2.1 mm jack, centre positive; two SS34 (3 A) into VMOT, so VMOT is the larger input less about 0.4 V; SMBJ12A (clamps near 20 V, under the DRV8311's 24 V maximum) and 220 uF on VMOT soak up the motor's braking energy (the diodes stop it reaching the supply); green LED; VM = VMOT / 16 (15 k / 1 k) through 49.9 ohm. |
| [**b3**](docs/HANDBOOK_amod_b.md#b3) BLDC driver | A three-phase driver for the gimbal motor: each phase high or low from an FPGA line, all three floated by a DAC; two phases' low-side currents on jacks. | DRV8311H (3-20 V, 5 A peak, 210 mohm) from VMB in 3x PWM mode: INHA on Pmod IO5, INHB on IO1, INHC on IO2, each phase high when its line is high and low when it is low; the three INL pins are EN.  COAST (0 / +1 V, 49.9 ohm) through a TLV3501 (threshold 0.58 V) on the driver's 3.3 V: high, every phase floats.  Straps left open: 9 A trip, 180 V/us, the current amplifiers at 1 V/A about 1.65 V; IA, IB = phase A's and B's low-side currents, the 1.65 V taken away by an OPA2171 on +-5 V: 1 V/A, + into the motor, through 49.9 ohm.  The motor on a 3-way screw terminal: C, B, A from the left (phase A out through b11's shunt and back).  Pmod: IO1, IO2, IO5. |
| [**b4**](docs/HANDBOOK_amod_b.md#b4) back-EMF | The back-EMF: phases A and B against the motor's neutral, divided by 14 and buffered. | Each phase through 13 k / 1 k; the three dividers' ends join at ground, so with every phase floating they make the motor's neutral; A and B followed by an OPA2171 on +-5 V: EA, EB = the phase / 14 through 49.9 ohm. |
| [**b5**](docs/HANDBOOK_amod_b.md#b5) gimbal | The gimbal motor on four slots over its sensors: a magnetic encoder under the shaft, two linear halls under the magnets, a reflective sensor under the rim. | Four radial slots 3.4 mm wide, 4.3-11.7 mm from the centre (M2-M3 screws on any of the 2804 patterns: 12 mm, 16 / 19 mm, 14 x 14).  MT6701 (14 bits, SSI: CLK on SCK, CSN on CS ENC, DO to b6's buffer; its analog output to b7) at the centre under a 6 x 2.5 mm diametric magnet on the shaft's end, 0.5-2 mm above it.  Two DRV5055A3 under the rotor's magnets 14.5 mm out, 17.1 degrees apart (120 electrical degrees for 7 pole pairs), to b10.  A QRE1113 16.5 mm out under the bell's rim, to b9.  Pmod: IO4, IO6. |
| [**b6**](docs/HANDBOOK_amod_b.md#b6) IMU | An IMU on SPI, and the buffer that lets the encoder share its MISO. | LSM6DSO (gyroscope to 2000 dps, accelerometer to 16 g, both to 6.66 kHz) on SPI mode 3 up to 10 MHz: CS IMU on Pmod IO8, SCK IO4, MOSI IO7, MISO IO3.  A 74LVC1G125 puts the encoder's DO on MISO only while CS ENC (IO6) is low; 100 k to 3.3 V holds each select high.  3.3 V from the board's rail.  Pmod: IO3, IO4, IO6, IO7, IO8. |
| [**b7**](docs/HANDBOOK_amod_b.md#b7) angle | The encoder's analog angle: a sawtooth once a turn, centred on 0. | The MT6701's OUT (0 to its 3.3 V over a turn) less 1.65 V (20 k / 20 k of the same 3.3 V, so it tracks), times 0.51, by an OPA810 on +-5 V: ANG = +-0.84 V through 49.9 ohm. |
| [**b8**](docs/HANDBOOK_amod_b.md#b8) vibration | A vibration pickup: a piezo disc's charge amplified. | The disc on a 2-way screw terminal through 1 k into an OPA810 charge amplifier on +-5 V: VIB = -Q / 1 nF above 160 Hz (1 M across), through 49.9 ohm. |
| [**b9**](docs/HANDBOOK_amod_b.md#b9) index | An index: the reflective sensor under the bell's rim sees a white mark once a turn. | The QRE1113 on b5 (its LED at 21 mA from 5 V through 180 ohm), its collector held at 0 V by an OPA810 on +-5 V, its emitter on -5 V through 100 ohm: IDX = 4.7 k x the collector current, 100 pF across, through 49.9 ohm. |
| [**b10**](docs/HANDBOOK_amod_b.md#b10) halls | The halls' two sinusoids: the rotor's electrical angle without the encoder. | Each DRV5055A3 on b5 (25 mV/mT about half its 5 V) less half its supply (20 k / 20 k, ratiometric) times 0.39 by an OPA810 on +-5 V, as AMOD-M's m9: HA, HB = 9.75 mV/mT through 49.9 ohm. |
| [**b11**](docs/HANDBOOK_amod_b.md#b11) phase current | Phase A's whole current, in line, both ways and through every PWM state. | Phase A from b3 through 0.05 ohm and back to the terminal, read by an INA240A1 (x20, common mode -4 to 80 V, built to reject the PWM's edges) about 2.5 V, and an OPA810 that takes the 2.5 V away: IPA = 1 V/A through 49.9 ohm. |
| [**b12**](docs/HANDBOOK_amod_b.md#b12) bus current | The driver's supply current, both ways: the power into the motor and the energy it gives back. | VMOT from b2 through 0.1 ohm (VMB on to b3), read by an INA181A1 (x20) about 2.5 V and an OPA810 difference amplifier, as AMOD-M's m7: I = 1 V/A, +-1.2 A, through 49.9 ohm. |

<!-- /board:amod_b -->

<!-- board:rf_mod -->
<a id="rf-mod"></a>

### RF-MOD: the RF board

<a href="docs/images/rf_mod-render-top.jpg"><img src="docs/images/rf_mod-render-top.jpg" alt="RF-MOD, the front, rendered" width="49%"></a> <a href="docs/images/rf_mod-render-bottom.jpg"><img src="docs/images/rf_mod-render-bottom.jpg" alt="RF-MOD, the back, rendered" width="49%"></a>

**[RF-MOD handbook](docs/HANDBOOK_rf_mod.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**r1**](docs/HANDBOOK_rf_mod.md#r1) diode mixer | A double-balanced diode-ring mixer: two baluns and four Schottky diodes (drawn on the silk) multiply RF by a +-1 square wave at the LO rate.  Passive: no power. | RF and LO 10-1000 MHz; IF DC-800 MHz (DC-coupled); LO +4 dBm (+1 to +7); 7.2 dB conversion loss; 60 dB LO-RF isolation; 1 dB compression at +1 dBm RF, IP3 +16 dBm. |
| [**r2**](docs/HANDBOOK_rf_mod.md#r2) 2.45 GHz filter | A 2.4-2.5 GHz band-pass filter (the Wi-Fi and Bluetooth band). | At most 1.2 dB of loss in the band; at least 30 dB down at 0.9 and 1.75 GHz, 35 dB at 1.9 GHz, 25 dB at 4.9 GHz; about 20 dB at 2.1 and 3.5 GHz; +27 dBm at most. |
| [**r4**](docs/HANDBOOK_rf_mod.md#r4) 915 MHz filter | A 902-928 MHz SAW band-pass filter (the 915 MHz ISM band: LoRa, RFID). | 1.1 dB of loss in the band; 40 dB or more 30 MHz outside it. |
| [**r5**](docs/HANDBOOK_rf_mod.md#r5) LNA | A low-noise amplifier: +19.5 dB with a 0.3 dB noise figure, the first stage of any receiver here. | 0.1-6 GHz; 19.5 dB; NF 0.3-0.5 dB from 0.5 to 3 GHz; OIP3 +39 dBm; 65 mA. |
| [**r7**](docs/HANDBOOK_rf_mod.md#r7) TX mixer | A passive mixer: moves a signal between RF and IF with an LO, up or down (the same tile does both). | RF 0.4-2.5 GHz (to 4 GHz with more loss); IF DC-200 MHz; LO 0 to +6 dBm (+4 dBm best); conversion loss 7-9 dB; IIP3 +25 dBm; RF and IF up to about +10 dBm. |
| [**r8**](docs/HANDBOOK_rf_mod.md#r8) RX mixer | A passive mixer: moves a signal between RF and IF with an LO, up or down (the same tile does both). | RF 0.4-2.5 GHz (to 4 GHz with more loss); IF DC-200 MHz; LO 0 to +6 dBm (+4 dBm best); conversion loss 7-9 dB; IIP3 +25 dBm; RF and IF up to about +10 dBm. |
| [**r9**](docs/HANDBOOK_rf_mod.md#r9) power | Power from USB-C (+5 V, and +7.8 V boosted for r12) and the board's 25 MHz reference oscillator. | TCXO +-2 ppm; REF OUT a 25 MHz square wave, 1.5 V p-p into 50 ohm (3.3 V into a high impedance).  Test loops on 3.3 V, 5 V and 7.8 V. |
| [**r10**](docs/HANDBOOK_rf_mod.md#r10) synthesizer | A frequency synthesizer: any frequency from 23.5 MHz to 6 GHz, locked to a 25 MHz reference and set over SPI from the FPGA.  Two outputs, OUT A+ and OUT A-, the same frequency and power 180 degrees apart: two mixers' LOs at once. | -4 to +5 dBm on each of OUT A+ and OUT A-; fractional-N; 80-120 kHz loop; a red LED when locked.  Pmod: IO1, IO2, IO3, IO4. |
| [**r12**](docs/HANDBOOK_rf_mod.md#r12) gain block | A gain block: +20 dB from DC to 6 GHz, up to +20 dBm out. | 20 dB (21.9 dB at 1 GHz); 1 dB compression at +20 dBm out; 97 mA from 7.8 V. |
| [**r13**](docs/HANDBOOK_rf_mod.md#r13) I/Q transmitter | A quadrature (I/Q) transmitter with its own synthesizer: two DAC signals, I and Q, become RF anywhere from 0.4 to 4.2 GHz with no image. | I and Q +-1 V into 50 ohm; RF about -3 dBm; sideband suppression about 42 dB untrimmed; referenced to the 25 MHz on r10's REF IN.  Pmod: IO2, IO3, IO5, IO6. |

<!-- /board:rf_mod -->

<!-- board:phmod -->
<a id="phmod"></a>

### PhMOD: the physics board

<a href="docs/images/phmod-render-top.jpg"><img src="docs/images/phmod-render-top.jpg" alt="PhMOD, the front, rendered" width="49%"></a> <a href="docs/images/phmod-render-bottom.jpg"><img src="docs/images/phmod-render-bottom.jpg" alt="PhMOD, the back, rendered" width="49%"></a>

**[PhMOD handbook](docs/HANDBOOK_phmod.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**h1**](docs/HANDBOOK_phmod.md#h1) power | Power: 5 V from USB-C, and -5 V and +-14 V made from it (the +-14 V for the pulse amplifier). | +5 V up to 2 A; -5 V at 200 mA; +13.9 V and -14.0 V at about 100 mA each; every rail on a 1 x 5 socket (+14, +5, ground, -5, -14); LEDs: green 5 V, red -5 V, yellow +14 V. |
| [**h2**](docs/HANDBOOK_phmod.md#h2) pulse amplifier | A pulse amplifier: a DAC's +-1 V becomes +-10 V into 50 ohm (1 W), for NMR and ESR transmit pulses.  Pmod IO1 turns it on. | Gain 10.1, DC to 30 MHz (190 MHz of small-signal bandwidth); +-10 V into 50 ohm; IO1 high: on, in about 0.1 ms; off with IO1 low, released or no host.  Pmod: IO1. |
| [**h3**](docs/HANDBOOK_phmod.md#h3) duplexer and preamp | The pulsed-NMR duplexer and preamplifier: the transmitter reaches the probe through crossed diodes, and the echo, through a quarter-wave cable, reaches a x12 low-noise amplifier. | TX IN to PROBE through 1.4 V of diodes; LINE clamped to +-0.7 V and terminated in 50 ohm; RX OUT = x12 (0.85 nV/rtHz), about 200 MHz wide. |
| [**h4**](docs/HANDBOOK_phmod.md#h4) coil driver | A coil driver (H-bridge): up to about 1.3 A either way into a coil, PWM from Pmod IO6, direction from IO7, current measured on MON. | About 1.3 A (cycle-by-cycle limit); MON 1.5 V per amp (0.75 V into 50 ohm); VM from USB (4.5-5 V, through an ideal diode) or 6-18 V on the upper terminal; the coil on the lower terminal.  Pmod: IO6, IO7. |
| [**h5**](docs/HANDBOOK_phmod.md#h5) HF receiver | A two-channel HF preamplifier: x9.9 (20 dB) on each channel with 0.7 nV/rtHz input noise, 50 ohm in and out. | x9.9 each; about 5 kHz to 100 MHz; NF about 2.5 dB; inputs up to about -10 dBm. |
| [**h6**](docs/HANDBOOK_phmod.md#h6) VLF loop amplifier | A VLF loop amplifier: x101 from 1.6 to 160 kHz for a loop antenna. | Gain 101; 1.6-160 kHz; LOOP is 50 k, not 50 ohm. |
| [**h7**](docs/HANDBOOK_phmod.md#h7) reflection bridge | A reflection bridge: REFL / INC is the reflection coefficient (S11) of whatever is on the DUT jack, magnitude and phase, DC to 30 MHz. | REFL / INC = Gamma: 0 for 50 ohm, +1 open, -1 short; better than -35 dB after open-short-load calibration. |
| [**h8**](docs/HANDBOOK_phmod.md#h8) coupled resonators | Two coupled 10 MHz LC resonators with varactor tuning: normal modes, the avoided crossing, an EIT analogue and parametric gain on one tile. | Two tanks near 10 MHz, Q about 30; coupling 1, 2.2 or 3.2 pF (DIP) splits them by 0.4-1.2 MHz; TUNE moves tank 2 by +-5 %; a 20 MHz pump on TUNE / PUMP gives parametric gain. |
| [**h9**](docs/HANDBOOK_phmod.md#h9) noise source | A switched noise source: avalanche noise from a transistor junction, amplified, from 10 kHz to 50 MHz.  Pmod IO8 turns it on. | On: tens to hundreds of nV/rtHz, flat to about 1 dB; off: the amplifier's own 6 nV/rtHz.  Pmod: IO8. |
| [**h10**](docs/HANDBOOK_phmod.md#h10) laser driver | A laser-diode driver: 0-100 mA set by a voltage, with an RF input (bias-T) to modulate the current at 20 MHz-3 GHz and a Pmod line that must be high for any light. | Lit only while Pmod IO5 is high: low, released or no host is dark (about 1 us either way); 100 mA per volt on SET (0-1 V); about 10 kHz loop bandwidth; RF IN 20 MHz-3 GHz, +10 dBm max; MON = the diode's voltage / 200 into 50 ohm.  Pmod: IO5. |

<!-- /board:phmod -->

<!-- board:iq_mod -->
<a id="iq-mod"></a>

### IQ-MOD: the second-level RF board

<a href="docs/images/iq_mod-render-top.jpg"><img src="docs/images/iq_mod-render-top.jpg" alt="IQ-MOD, the front, rendered" width="49%"></a> <a href="docs/images/iq_mod-render-bottom.jpg"><img src="docs/images/iq_mod-render-bottom.jpg" alt="IQ-MOD, the back, rendered" width="49%"></a>

**[IQ-MOD handbook](docs/HANDBOOK_iq_mod.md)**: how to cable each tile, what to expect, its limits, the experiments, the parts.

| tile | what it does | in numbers |
|---|---|---|
| [**q1**](docs/HANDBOOK_iq_mod.md#q1) I/Q modulator | An I/Q modulator with an outside LO: the two DACs' I and Q onto a carrier from 0.4 to 6 GHz.  It shares its LO with q2, so the two work as a coherent pair. | I and Q +-1 V into 50 ohm; LO 0 dBm (-6 to +6 dBm); about -3 dBm of RF; untrimmed, the image about 48 dB down (0.9 to 3.5 GHz) and the carrier about 30 dB; baseband flat to 95 MHz. |
| [**q2**](docs/HANDBOOK_iq_mod.md#q2) I/Q demodulator | An I/Q demodulator: brings RF from 0.4 to 6 GHz down to baseband I and Q for the two ADCs. | About -4 dBm of RF gives +-1 V at the ADCs; LO 0 dBm (-6 to +6 dBm); baseband from DC past the ADCs' bandwidth. |
| [**q3**](docs/HANDBOOK_iq_mod.md#q3) synthesizer | The synthesizer: any frequency from 23.5 MHz to 6 GHz, locked to 25 MHz, set over SPI.  Its two outputs (OUT A+ and OUT A-, 180 degrees apart) are the LOs of q1 and q2 at once. | -4 to +5 dBm on each of OUT A+ and OUT A- (set -1 dBm: q1 wants 0, q2 -6 to +6); 80-120 kHz loop; red LED when locked; REF IN 50 ohm, 0.8 to 3.3 V p-p.  Pmod: IO1, IO2, IO3, IO4. |
| [**q4**](docs/HANDBOOK_iq_mod.md#q4) LNA | A low-noise amplifier: +19.5 dB with a 0.3 dB noise figure (RF-MOD's r5). | 0.1-6 GHz; 19.5 dB; NF 0.3-0.5 dB; OIP3 +39 dBm. |
| [**q5**](docs/HANDBOOK_iq_mod.md#q5) coupler | A dual directional coupler: a 50 ohm line from IN to OUT that hands a sample of the wave going forward to FWD and of the wave coming back from OUT to REFL.  With q1 and q2, a vector network analyzer that measures reflection (S11) as well as transmission. | Two couplers back to back; FWD and REFL 25 dB below their waves from 0.67 to 2.7 GHz (27 dB at 0.6 GHz, 14 dB at 3.5 GHz); about 20 dB of directivity; 0.3 dB through; +35 dBm through. |
| [**q6**](docs/HANDBOOK_iq_mod.md#q6) log detector | A power meter: a logarithmic detector whose output falls 11 mV for every dB of RF from -60 to 0 dBm, 1 MHz to 8 GHz. | -60 to 0 dBm; 11 mV/dB at OUT (25 at the chip); 10 ns response; OUT 0.27-0.95 V into a high impedance (half into 50 ohm). |
| [**q7**](docs/HANDBOOK_iq_mod.md#q7) noise source | A switched noise source: avalanche noise from a transistor junction, amplified, from 50 MHz to 4 GHz.  Pmod IO6 turns it on. | IO6 high: a flat floor about 15-30 dB above kT (measure its ENR); IO6 low: a 50 ohm load at room temperature (a 20 dB pad keeps OUT matched).  Pmod: IO6. |
| [**q8**](docs/HANDBOOK_iq_mod.md#q8) GNSS front end | A GNSS (GPS L1) front end: SAW filter, low-noise amplifier, SAW filter, with 3.3 V on the antenna jack for an active antenna. | About 19 dB of gain from 1559 to 1606 MHz (GPS L1, Galileo E1, BeiDou B1, GLONASS L1); 1.5 dB noise figure; 50 dB of rejection at 900 MHz and 2.4 GHz; 3.3 V on ANT for an antenna of up to 40 mA, behind a resettable fuse. |
| [**q9**](docs/HANDBOOK_iq_mod.md#q9) ODMR loop | A one-turn, 1.6 mm loop in a 50 ohm through-line: the microwave field for optically detected magnetic resonance (ODMR) of NV centres in diamond. | About 50 uT (0.5 G) at its centre for +20 dBm through it into 50 ohm; DC-6 GHz, no tuning; a Rabi frequency near 1 MHz. |
| [**q10**](docs/HANDBOOK_iq_mod.md#q10) power | Power: 5 V from USB-C and -5 V made from it. | +5 V up to 1.5 A; -5 V at 200 mA (25 used); a test loop on each. |
| [**q11**](docs/HANDBOOK_iq_mod.md#q11) switch | An RF switch (single pole, double throw): connects RFC to RF1 or to RF2 under FPGA control; the unused throw is terminated in 50 ohm. | 0.5-6 GHz; 0.7 dB through; 31 dB isolation at 2.5 GHz; switches in about 100 ns; up to +30 dBm.  Pmod: IO5, IO8. |

<!-- /board:iq_mod -->

## Get your own

1. Read the warning at the top: rev B has not been built yet.
2. [`docs/MANUFACTURING.md`](docs/MANUFACTURING.md) goes through the order at JLCPCB for each board.  Everything to upload is in
   `out/<board>/`: Gerbers, parts list, placement file.  Every part is placed by machine; nothing is left to solder.
3. [`docs/KIT.md`](docs/KIT.md) is the shopping list for the bench: supplies, cables, terminators, motors, antennas.

## What is in this repository

| if you want | look in |
|---|---|
| to use a board | `docs/HANDBOOK_*.md`, one a board |
| to order one | `docs/MANUFACTURING.md`, `out/<board>/` |
| the KiCad 10 files | `hardware/`; each board's schematic as a PDF is in `out/<board>/` |
| to test a new board | [`BRINGUP.md`](BRINGUP.md) and `bringup/`: the plan, the tool that runs the instruments, the state so far (for the rev A AMOD-P and AMOD-A, and for rev B of the other seven) |
| to drive the Pmod lines from a PC | [`gateware/pmodbench/`](gateware/pmodbench/README.md), a bitstream and Python driver for ECP5-2ADC-2DAC **rev A**; it is not yet built for rev B, the one these boards plug into |
| why it is the way it is | `docs/DESIGN_NOTES.md`, `PLAN.md`, `PLAN_LEVEL2.md`; every prompt and response is in [`CLAUDE_CODE_CHAT.md`](CLAUDE_CODE_CHAT.md) |
| to change a board | `boards/<board>.py` |

**The boards are written as code.**  `boards/<board>.py` declares each tile's parts, wires and texts, and `scripts/` makes the
schematic, the board, the factory files and the handbooks from it.  With KiCad 10 and Python 3:

```
./make.py                       # everything, all nine boards
./make.py --board amod_a        # one board
./make.py --jobs 4              # four boards at a time
python3 scripts/render_boards.py       # the pictures (Blender; minutes a board)
```

A build stops at the first check that fails: KiCad's electrical and design rules, the schematic against the tiles, every Pmod pin
against the specification, every supply pin against its data sheet, and the factory files (each part's code, stock, outline and rotation).

The design rules behind the boards are in [ai-pcb-design](https://github.com/gallicchio/ai-pcb-design), a public guide.  Older
comments here cite it as `CLAUDE_PCB.md` with a section number; its
[LEGACY.md](https://github.com/gallicchio/ai-pcb-design/blob/main/LEGACY.md) says where each section went.

## License and credit

Open hardware (CERN-OHL-P-2.0) and open source: [`LICENSE`](LICENSE) says which licence covers what.

Designed by Jason Gallicchio and Claude (Anthropic).  Every prompt and response is in [`CLAUDE_CODE_CHAT.md`](CLAUDE_CODE_CHAT.md).

Questions, ideas or collaboration: Jason Gallicchio, jason@hmc.edu
