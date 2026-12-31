#!/usr/bin/env python3
"""The project symbol library, hardware/lib/amod.kicad_sym: box symbols for the chips KiCad's libraries lack.

Each symbol is a rectangle with its pins on the left and right at 2.54 mm, named from the datasheet (the pin
tables are quoted in the comments with the datasheet's page).  gen_sch registers the library as "amod:" so a
part's symbol can be "amod:MC1496".
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "hardware", "lib", "amod.kicad_sym")


def _esc(s):
    return s.replace('"', '\\"')


def box(name, ref, pins_left, pins_right, footprint="", desc="", width=None):
    """pins_left / pins_right: [(number, name, type)] top to bottom; type: input, output, power_in, power_out,
    passive, bidirectional, open_collector, no_connect."""
    n = max(sum(1 for p in pins_left if len(p) < 4), sum(1 for p in pins_right if len(p) < 4))
    h = (n + 1) * 2.54
    w = width or 12.7
    top = h / 2
    out = []
    out.append(f'  (symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)')
    out.append(f'    (property "Reference" "{ref}" (at {-w/2:.2f} {top + 1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    out.append(f'    (property "Value" "{name}" (at {-w/2:.2f} {-top - 1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    out.append(f'    (property "Footprint" "{_esc(footprint)}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Description" "{_esc(desc)}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (symbol "{name}_0_1"')
    out.append(f'      (rectangle (start {-w/2:.2f} {top:.2f}) (end {w/2:.2f} {-top:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))')
    out.append('    )')
    out.append(f'    (symbol "{name}_1_1"')
    for side, pins in (("L", pins_left), ("R", pins_right)):
        i = 0
        for pin in pins:
            num, pname, ptype = pin[:3]
            stacked = len(pin) > 3 and pin[3] == "stack"          # on the previous pin of this side, hidden (one net)
            if not stacked:
                i += 1
            else:
                ptype = "passive"           # a hidden power input would make a global net of its name (KiCad's legacy rule)
            y = top - 2.54 * i
            if side == "L":
                x, rot = -w / 2 - 2.54, 0
            else:
                x, rot = w / 2 + 2.54, 180
            out.append(f'      (pin {ptype} line (at {x:.2f} {y:.2f} {rot}) (length 2.54)' + (' (hide yes)' if stacked else ''))
            out.append(f'        (name "{_esc(pname)}" (effects (font (size 1.27 1.27))))')
            out.append(f'        (number "{num}" (effects (font (size 1.27 1.27)))))')
    out.append('    )')
    out.append('  )')
    return "\n".join(out)


SYMBOLS = [
    # MC1496 (onsemi MC1496DR2G, SOIC-14; datasheet page 1 "pin connections"): 1 SIG+, 2 GAIN, 3 GAIN, 4 SIG-, 5 BIAS, 6 OUT+,
    # 8 CARRIER-IN, 10 CARRIER+IN, 12 OUT-, 14 VEE; 7, 9, 11, 13 NC
    box("MC1496", "U", [("1", "SIG+", "input"), ("4", "SIG-", "input"), ("8", "CAR+", "input"), ("10", "CAR-", "input"),
                        ("2", "GAIN", "passive"), ("3", "GAIN", "passive"), ("5", "BIAS", "passive")],
        [("6", "OUT+", "output"), ("12", "OUT-", "output"), ("14", "VEE", "power_in"),
         ("7", "NC", "passive"), ("9", "NC", "passive"), ("11", "NC", "passive"), ("13", "NC", "passive")],
        "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", "balanced modulator / demodulator (Gilbert cell)"),
    # TMP235 (TI TMP235A4DBZR, SOT-23-3; datasheet pin functions): 1 VDD, 2 VOUT, 3 GND
    box("TMP235", "U", [("1", "VDD", "power_in"), ("3", "GND", "power_in")], [("2", "VOUT", "output")],
        "Package_TO_SOT_SMD:SOT-23", "analog temperature sensor, 10 mV/K + 500 mV", width=10.16),
    # SN74LVC2G17 (TI SN74LVC2G17DBVR, SOT-23-6; SCES381O table 4-1): 1 1A, 2 GND, 3 2A, 4 2Y, 5 VCC, 6 1Y
    box("LVC2G17", "U", [("1", "1A", "input"), ("3", "2A", "input"), ("2", "GND", "power_in")], [("6", "1Y", "output"), ("4", "2Y", "output"), ("5", "VCC", "power_in")],
        "Package_TO_SOT_SMD:SOT-23-6", "dual Schmitt-trigger buffer", width=10.16),
    # LM2776 (TI LM2776DBVR, SOT-23-6; SNVSA56B pin functions): 1 VOUT, 2 GND, 3 VIN, 4 EN, 5 C1+, 6 C1-
    box("LM2776", "U", [("3", "VIN", "power_in"), ("4", "EN", "input"), ("5", "C1+", "passive"), ("6", "C1-", "passive")],
        [("1", "VOUT", "power_out"), ("2", "GND", "power_in")],
        "Package_TO_SOT_SMD:SOT-23-6", "switched-capacitor voltage inverter, 200 mA, 2 MHz"),
    # LM2663M (TI, SOIC-8; datasheet section 5): 1 SD (ground to run), 2 CAP+, 3 GND, 4 CAP-, 5 OUT, 6 LV, 7 OSC, 8 V+
    box("LM2663", "U", [("8", "V+", "power_in"), ("1", "SD", "input"), ("7", "OSC", "input"), ("6", "LV", "input"), ("2", "CAP+", "passive"), ("4", "CAP-", "passive")],
        [("5", "OUT", "power_out"), ("3", "GND", "power_in")],
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "switched-capacitor voltage inverter, 200 mA, SOIC-8"),
    # TMUX4053 (TI, TSSOP-16; datasheet Table 6-3): 1 S2B, 2 S2A, 3 S3B, 4 D3, 5 S3A, 6 EN-bar, 7 VSS, 8 GND, 9 SEL3,
    # 10 SEL2, 11 SEL1, 12 S1A, 13 S1B, 14 D1, 15 D2, 16 VDD (SELx low: Dx to SxA)
    box("TMUX4053", "U", [("11", "SEL1", "input"), ("10", "SEL2", "input"), ("9", "SEL3", "input"), ("6", "~{EN}", "input"),
                          ("12", "S1A", "passive"), ("13", "S1B", "passive"), ("2", "S2A", "passive"), ("1", "S2B", "passive"), ("5", "S3A", "passive"), ("3", "S3B", "passive")],
        [("16", "V+", "power_in"), ("7", "V-", "power_in"), ("8", "GND", "power_in"), ("14", "D1", "passive"), ("15", "D2", "passive"), ("4", "D3", "passive")],
        "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", "three SPDT analog switches, +-5 V, TSSOP-16", width=12.7),
    # TLC555CDR (TI, SOIC-8): 1 GND, 2 TRIG, 3 OUT, 4 RESET, 5 CONT, 6 THRES, 7 DISCH, 8 VDD
    box("TLC555", "U", [("2", "TRIG", "input"), ("6", "THRES", "input"), ("7", "DISCH", "open_collector"), ("5", "CONT", "passive"), ("4", "~{RESET}", "input")],
        [("8", "VDD", "power_in"), ("3", "OUT", "output"), ("1", "GND", "power_in")], "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "CMOS 555 timer, SOIC-8", width=10.16),
    # SN74LVC1G3157 (TI, SOT-23-6 DBV): 1 B2, 2 GND, 3 B1, 4 A, 5 VCC, 6 S (S low: A to B1); the analog pins passive, so
    # a reference or ground on them is no conflict
    box("SW3157", "U", [("6", "S", "input"), ("3", "B1", "passive"), ("1", "B2", "passive")], [("5", "VCC", "power_in"), ("4", "A", "passive"), ("2", "GND", "power_in")],
        "Package_TO_SOT_SMD:SOT-23-6", "SPDT analog switch, SOT-23-6", width=10.16),
    # TLV3201 (TI, SC-70-5 DCK; datasheet pin descriptions): 1 OUT, 2 GND, 3 IN+, 4 IN-, 5 VCC
    box("TLV3201", "U", [("3", "IN+", "input"), ("4", "IN-", "input"), ("2", "GND", "power_in")], [("5", "VCC", "power_in"), ("1", "OUT", "output")],
        "Package_TO_SOT_SMD:SOT-353_SC-70-5", "40 ns comparator, 1.2 mV hysteresis, SC-70-5", width=10.16),
    # DMMT3904W (Diodes, SOT-363; its datasheet's pin-out and EasyEDA's symbol agree): 1 B2, 2 B1, 3 C1, 4 E1, 5 E2, 6 C2 -- both
    # bases on one side, both emitters on the other.  Rev A's first build gave it the BCM857BS's pinout (below), which
    # would have left c9 and c10 dead; caught by reading the datasheet's drawing for the DOA list (Prompt 19).
    box("NPN2_SOT363", "Q", [("2", "B1", "input"), ("1", "B2", "input")], [("3", "C1", "passive"), ("4", "E1", "passive"), ("6", "C2", "passive"), ("5", "E2", "passive")],
        "Package_TO_SOT_SMD:SOT-363_SC-70-6", "matched NPN pair, SOT-363", width=10.16),
    # BCM857BS (Diodes, SOT-363; its datasheet's pin-out): 1 E1, 2 B1, 3 C2, 4 E2, 5 B2, 6 C1
    box("PNP2_SOT363", "Q", [("2", "B1", "input"), ("5", "B2", "input")], [("1", "E1", "passive"), ("6", "C1", "passive"), ("4", "E2", "passive"), ("3", "C2", "passive")],
        "Package_TO_SOT_SMD:SOT-363_SC-70-6", "matched PNP pair, SOT-363", width=10.16),
    # BCX56-16 (Nexperia, SOT-89): 1 B, 2 C (and the tab), 3 E
    box("NPN_SOT89", "Q", [("1", "B", "input")], [("2", "C", "passive"), ("3", "E", "passive")],
        "Package_TO_SOT_SMD:SOT-89-3", "NPN power transistor, SOT-89", width=7.62),
    # OPA810IDBVR (TI, SOT-23-5; the standard single op amp pinout): 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+
    box("OPA_SOT23-5", "U", [("3", "+IN", "input"), ("4", "-IN", "input"), ("2", "V-", "power_in")], [("5", "V+", "power_in"), ("1", "OUT", "output")],
        "Package_TO_SOT_SMD:SOT-23-5", "single op amp, SOT-23-5 (OUT 1, V- 2, +IN 3, -IN 4, V+ 5)", width=10.16),
    # OPA847IDR (TI, SOIC-8): 1 NC, 2 -IN, 3 +IN, 4 -VS, 5 NC, 6 OUT, 7 +VS, 8 DIS (open = enabled); the two NC pins are
    # drawn as passive pins so a board may run a track through them (A4 carries its feedback node through pin 1)
    box("OPA847_SOIC8", "U", [("1", "NC", "passive"), ("2", "-IN", "input"), ("3", "+IN", "input"), ("4", "-VS", "power_in")],
        [("8", "DIS", "input"), ("7", "+VS", "power_in"), ("6", "OUT", "output"), ("5", "NC", "passive")],
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "OPA847 wideband low-noise op amp, SOIC-8", width=10.16),
    # OPA847IDBVR (TI, SOT-23-6, the DBV pin configuration): 1 OUT, 2 -VS, 3 +IN, 4 -IN, 5 DIS (high or open: enabled), 6 +VS
    box("OPA847_SOT23-6", "U", [("3", "+IN", "input"), ("4", "-IN", "input"), ("2", "-VS", "power_in")],
        [("6", "+VS", "power_in"), ("5", "DIS", "input"), ("1", "OUT", "output")],
        "Package_TO_SOT_SMD:SOT-23-6", "OPA847 wideband low-noise op amp, SOT-23-6 (OUT 1, -VS 2, +IN 3, -IN 4, DIS 5, +VS 6)", width=10.16),
    # LT6230CS6 (ADI, TSOT-23-6): the SOT-23-5 op amp pinout plus SHDN-bar on pin 6 (tie to V+ to run)
    box("OPA_SOT23-6", "U", [("3", "+IN", "input"), ("4", "-IN", "input"), ("2", "V-", "power_in")],
        [("5", "V+", "power_in"), ("6", "~{SHDN}", "input"), ("1", "OUT", "output")],
        "Package_TO_SOT_SMD:SOT-23-6", "single op amp with shutdown, SOT-23-6 (OUT 1, V- 2, +IN 3, -IN 4, V+ 5, SHDN 6)", width=10.16),
    # PJ-320A 3.5 mm jack as JLCPCB numbers its pads: 2 sleeve, 3 ring 2, 4 ring 1, 5 tip
    box("JACK35", "J", [("2", "S", "passive"), ("3", "R2", "passive")], [("5", "T", "passive"), ("4", "R1", "passive")],
        "amod:Jack_3.5mm_PJ-320A", "3.5 mm 4-pole jack, PJ-320A", width=7.62),
    # PAM8302AASCR (Diodes, MSOP-8, the only one JLCPCB stocks; the datasheet's application circuit and JLCPCB's symbol):
    # 1 SD, 2 NC, 3 IN+, 4 IN-, 5 VO+, 6 VDD, 7 GND, 8 VO-
    box("PAM8302_MSOP8", "U", [("3", "IN+", "input"), ("4", "IN-", "input"), ("1", "SD", "input"), ("2", "NC", "no_connect"), ("7", "GND", "power_in")],
        [("6", "VDD", "power_in"), ("5", "VO+", "output"), ("8", "VO-", "output")],
        "Package_SO:MSOP-8_3x3mm_P0.65mm", "PAM8302A 2.5 W filterless class-D amplifier, MSOP-8", width=10.16),
    # TC32H4 25 MHz TCXO (Taitien, 3.2 x 2.5 mm, 4 pads): 1 EN/NC, 2 GND, 3 OUT, 4 VCC (the 3225 TCXO convention; CostasLink)
    box("TCXO_3225", "X", [("1", "EN", "input"), ("2", "GND", "power_in")], [("4", "VCC", "power_in"), ("3", "OUT", "output")],
        "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "TCXO, LVCMOS out", width=10.16),
    # MAX2871 (ADI, TQFN-32 5 x 5; datasheet "Pin Description", the table CostasLink's gen/symbols.py quotes): the reference,
    # the SPI and the loop filter on the left; the supplies, the four open-collector RF outputs and the grounds on the right
    box("MAX2871", "U", [("29", "REF_IN", "input"), ("1", "CLK", "input"), ("2", "DATA", "input"), ("3", "LE", "input"), ("4", "CE", "input"),
                         ("26", "RFOUT_EN", "input"), ("30", "MUX", "output"), ("25", "LD", "output"), ("7", "CP_OUT", "output"), ("20", "TUNE", "input"),
                         ("22", "RSET", "passive"), ("5", "SW", "passive"), ("19", "NOISE_FILT", "passive"), ("23", "BIAS_FILT", "passive"), ("24", "REG", "passive")],
        [("6", "VCC_CP", "power_in"), ("10", "VCC_PLL", "power_in"), ("28", "VCC_DIG", "power_in"), ("32", "VCC_SD", "power_in"), ("17", "VCC_VCO", "power_in"),
         ("16", "VCC_RF", "power_in"), ("12", "RFOUTA+", "output"), ("13", "RFOUTA-", "output"), ("14", "RFOUTB+", "output"), ("15", "RFOUTB-", "output"),
         ("8", "GND", "power_in"), ("9", "GND", "power_in"), ("27", "GND", "power_in"), ("31", "GND", "power_in"), ("21", "GND", "power_in"),
         ("18", "GND", "power_in"), ("11", "GND", "power_in"), ("33", "EP", "power_in")],
        "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm", "MAX2871 23.5 MHz to 6 GHz fractional-N synthesizer with VCOs, TQFN-32", width=17.78),
    # GALI-84+ (Mini-Circuits, SOT-89): 1 RF IN, 2 GND (the tab), 3 RF OUT and DC in
    box("GALI84", "U", [("1", "IN", "input")], [("3", "OUT", "output"), ("2", "GND", "power_in")],
        "Package_TO_SOT_SMD:SOT-89-3", "Mini-Circuits GALI-84+ MMIC amplifier, SOT-89 (1 IN, 2 GND, 3 OUT + DC)", width=10.16),
    # B39921B2672P810 915 MHz SAW (RF360, 1.4 x 1.1, 5 pads; the datasheet's section 4 and EasyEDA's symbol): 1 IN, 4 OUT,
    # 2 / 3 / 5 ground.  Rev A's first build had 3 OUT and 4 ground, which grounds the output (scripts/check_pinouts.py,
    # Prompt 19).
    box("SAW915", "FL", [("1", "IN", "passive"), ("2", "GND", "power_in"), ("5", "GND", "power_in")], [("4", "OUT", "passive"), ("3", "GND", "power_in")],
        "amod:Filter_SAW_1411-5P_B39921", "915 MHz SAW band-pass filter, 1.4 x 1.1 mm", width=10.16),
    # ADL5350 (ADI, LFCSP-8 2 x 3; datasheet Table 6): 1 and 8 RF/IF (tied inside), 2 and 5 GND, 3 LOIN, 4 and 7 NC (ground them), paddle 9
    box("ADL5350", "U", [("1", "RF/IF", "passive"), ("8", "RF/IF", "passive"), ("3", "LOIN", "input")],
        [("6", "VPOS", "power_in"), ("2", "GND", "power_in"), ("5", "GND", "power_in"), ("4", "NC", "passive"), ("7", "NC", "passive"), ("9", "EP", "power_in")],
        "amod:LFCSP-8_2x3mm_P0.5mm_ADL5350", "ADL5350 LF to 4 GHz passive mixer with LO buffer, LFCSP-8", width=10.16),
    # QPL9547 (Qorvo, DFN-8 2 x 2; datasheet pad table): 1 Vbias, 2 RF In, 6 Shut Down (low = on), 7 RF Out and VDD, 3 4 5 8 NC, 9 paddle
    box("QPL9547", "U", [("2", "RF_IN", "input"), ("1", "VBIAS", "passive"), ("6", "SD", "input")],
        [("7", "RF_OUT", "output"), ("3", "NC", "passive"), ("4", "NC", "passive"), ("5", "NC", "passive"), ("8", "NC", "passive"), ("9", "GND", "power_in")],
        "Package_DFN_QFN:DFN-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm", "QPL9547 0.1-6 GHz LNA, DFN-8 2 x 2", width=10.16),
    # TRF3722 (TI, VQFN-48 7 x 7; datasheet section 5 "Pin Functions"): baseband, reference, serial port and loop on the left;
    # the supplies, the outputs and the grounds on the right
    box("TRF3722", "U", [("27", "BBI_P", "input"), ("29", "BBI_N", "input"), ("10", "BBQ_P", "input"), ("8", "BBQ_N", "input"), ("44", "REFIN", "input"),
                         ("48", "CLK", "input"), ("47", "DATA", "input"), ("46", "LE", "input"), ("1", "PD", "input"), ("31", "EXT_VCO", "passive"),
                         ("41", "CP_OUT", "output"), ("34", "VTUNE", "input"), ("2", "RDBK", "output"), ("3", "LD", "output"),
                         ("18", "RFOUT", "output"), ("39", "LO_OUTP", "output"), ("38", "LO_OUTN", "output")],
        [("4", "VCC_DIG", "power_in"), ("6", "VCC_LO1", "power_in"), ("14", "VCC_MOD1", "power_in"), ("16", "VCC_MOD2", "power_in"),
         ("21", "VCC_MOD3", "power_in"), ("23", "VCC_MOD4", "power_in"), ("42", "VCC_PLL", "power_in"), ("33", "VCC_VCO", "power_in"),
         ("35", "VCC_LO2", "power_in"), ("32", "VCC_TK", "power_in"), ("5", "GND", "power_in")]
        + [(n, "GND", "power_in", "stack") for n in ("7", "11", "15", "17", "19", "20", "22", "26", "30", "37", "40", "43", "45", "49")]
        + [("9", "NC", "passive"), ("12", "NC", "passive"), ("13", "NC", "passive"), ("24", "NC", "passive"), ("25", "NC", "passive"),
           ("28", "NC", "passive")] + [("36", "NC", "passive")],
        "Package_DFN_QFN:Texas_RGZ0048A_VQFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm", "TRF3722 I/Q modulator with PLL and VCO, 400-4200 MHz, VQFN-48", width=17.78),
    # ADL5375-05 (ADI, LFCSP-24 4 x 4; datasheet Table 4): 1 DSOP (high: output off), 3 LOIP, 4 LOIN, 9 QBBN, 10 QBBP, 16 RFOUT,
    # 18 VPS1, 21 IBBP, 22 IBBN, 24 VPS2; COM 2 5 8 11 12 14 17 19 20 23 and the paddle; 6 7 13 15 NC
    box("ADL5375", "U", [("21", "IBBP", "input"), ("22", "IBBN", "input"), ("10", "QBBP", "input"), ("9", "QBBN", "input"),
                         ("3", "LOIP", "input"), ("4", "LOIN", "input"), ("1", "DSOP", "input")],
        [("16", "RFOUT", "output"), ("18", "VPS1", "power_in"), ("24", "VPS2", "power_in"), ("2", "COM", "power_in")]
        + [(n, "COM", "power_in", "stack") for n in ("5", "8", "11", "12", "14", "17", "19", "20", "23", "25")]
        + [("6", "NC", "passive"), ("7", "NC", "passive"), ("13", "NC", "passive"), ("15", "NC", "passive")],
        "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.5x2.5mm", "ADL5375-05 I/Q modulator, 0.4-6 GHz, LFCSP-24", width=12.7),
    # ADL5380 (ADI, LFCSP-24 4 x 4; datasheet Table 4): 3 IHI, 4 ILO, 15 QLO, 16 QHI, 6 13 24 VCC, 7 ENBL (low: on), 9 LOIP,
    # 10 LOIN, 19 ADJ, 21 RFIN, 22 RFIP; GND 1 2 5 8 11 14 17 18 20 23 and the paddle; 12 NC
    box("ADL5380", "U", [("22", "RFIP", "input"), ("21", "RFIN", "input"), ("9", "LOIP", "input"), ("10", "LOIN", "input"),
                         ("7", "ENBL", "input"), ("19", "ADJ", "passive")],
        [("3", "IHI", "output"), ("4", "ILO", "output"), ("16", "QHI", "output"), ("15", "QLO", "output"), ("6", "VCC", "power_in"),
         ("13", "VCC", "power_in", "stack"), ("24", "VCC", "power_in", "stack"), ("1", "GND", "power_in")]
        + [(n, "GND", "power_in", "stack") for n in ("2", "5", "8", "11", "14", "17", "18", "20", "23", "25")]
        + [("12", "NC", "passive")],
        "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.5x2.5mm", "ADL5380 I/Q demodulator, 0.4-6 GHz, LFCSP-24", width=12.7),
    # AD8318 (ADI, LFCSP-16 4 x 4; datasheet Table 3): 1 2 11 12 CMIP, 3 4 VPSI, 5 CLPF, 6 VOUT, 7 VSET, 8 CMOP, 9 VPSO, 10 TADJ,
    # 13 TEMP, 14 INHI, 15 INLO, 16 ENBL; the paddle is CMIP
    box("AD8318", "U", [("14", "INHI", "input"), ("15", "INLO", "input"), ("16", "ENBL", "input"), ("7", "VSET", "input"),
                        ("10", "TADJ", "passive"), ("5", "CLPF", "passive")],
        [("6", "VOUT", "output"), ("13", "TEMP", "output"), ("3", "VPSI", "power_in"), ("4", "VPSI", "power_in", "stack"), ("9", "VPSO", "power_in"),
         ("8", "CMOP", "power_in"), ("1", "CMIP", "power_in")] + [(n, "CMIP", "power_in", "stack") for n in ("2", "11", "12", "17")],
        "Package_DFN_QFN:QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm", "AD8318 1 MHz-8 GHz 60 dB log detector, LFCSP-16", width=12.7),
    # MAX2659 (Maxim, UDFN-6 1.5 x 1.0; datasheet Pin Description): 1 2 GND, 3 RFIN, 4 VCC, 5 SHDN (high: on), 6 RFOUT
    box("MAX2659", "U", [("3", "RFIN", "input"), ("5", "SHDN", "input"), ("1", "GND", "power_in")],
        [("6", "RFOUT", "output"), ("4", "VCC", "power_in"), ("2", "GND", "power_in")],
        "amod:UDFN-6_1.5x1.0mm_P0.5mm_MAX2659", "MAX2659 GNSS LNA, UDFN-6", width=10.16),
    # SAFFB1G56KB0F0AR1X (Murata, 1.1 x 0.9, 5 pads): 1 and 4 the unbalanced ports, 2 3 5 ground
    box("SAW1G57", "FL", [("1", "IN", "passive"), ("2", "GND", "power_in"), ("5", "GND", "power_in")], [("4", "OUT", "passive"), ("3", "GND", "power_in")],
        "amod:Filter_SAW_1109-5P_SAFFB1G56", "GNSS SAW band-pass filter 1561 / 1575 / 1602 MHz, 1.1 x 0.9 mm", width=10.16),
    # ADL5611 (ADI, SOT-89; datasheet Table 4): 1 RFIN, 2 GND (and the tab), 3 RFOUT and the supply through a choke
    box("ADL5611", "U", [("1", "IN", "input")], [("3", "OUT", "output"), ("2", "GND", "power_in")],
        "Package_TO_SOT_SMD:SOT-89-3", "ADL5611 22 dB gain block, 30 MHz-6 GHz, SOT-89 (1 IN, 2 GND, 3 OUT + DC)", width=10.16),
    # SKY13370-374LF (Skyworks, DFN-6 1.5 x 1.5; datasheet Table 1): 1 V1, 2 RFC, 3 V2, 4 RF2, 5 GND, 6 RF1, paddle 7
    box("SKY13370", "U", [("2", "RFC", "passive"), ("1", "V1", "input"), ("3", "V2", "input")],
        [("6", "RF1", "passive"), ("4", "RF2", "passive"), ("5", "GND", "power_in"), ("7", "EP", "power_in")],
        "amod:DFN-6-1EP_1.5x1.5mm_P0.5mm_SKY13370", "SKY13370 absorptive SPDT 0.5-6 GHz, DFN-6 1.5 x 1.5", width=10.16),
    # THS3491 (TI, VQFN-16 RGT; datasheet Pin Functions): 1 FB (the output, for the feedback resistor), 3 VIN-, 4 VIN+, 5 GND (PD's
    # reference), 6 TJ_SENSE, 7 8 -VS, 10 11 VOUT, 13 14 +VS, 16 PD (low = off); 2 9 12 15 NC; 17 the isolated thermal pad
    box("THS3491_RGT", "U", [("4", "VIN+", "input"), ("3", "VIN-", "input"), ("1", "FB", "output"), ("16", "PD", "input"), ("5", "GND", "power_in"),
                             ("6", "TJ", "output")],
        [("10", "VOUT", "output"), ("11", "VOUT", "output", "stack"), ("13", "+VS", "power_in"), ("14", "+VS", "power_in", "stack"),
         ("7", "-VS", "power_in"), ("8", "-VS", "power_in", "stack"), ("17", "PAD", "passive"), ("2", "NC", "passive"), ("9", "NC", "passive"),
         ("12", "NC", "passive"), ("15", "NC", "passive")],
        "Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm", "THS3491 900 MHz 420 mA current-feedback amplifier, VQFN-16", width=12.7),
    # DRV8876 (TI, HTSSOP-16 PWP; datasheet Pin Functions): 1 EN/IN1, 2 PH/IN2, 3 nSLEEP, 4 nFAULT, 5 VREF, 6 IPROPI, 7 IMODE,
    # 8 OUT1, 9 PGND, 10 OUT2, 11 VM, 12 VCP, 13 CPH, 14 CPL, 15 GND, 16 PMODE, 17 the thermal pad
    box("DRV8876", "U", [("1", "EN/IN1", "input"), ("2", "PH/IN2", "input"), ("3", "~{SLEEP}", "input"), ("16", "PMODE", "input"), ("7", "IMODE", "input"),
                         ("5", "VREF", "input"), ("6", "IPROPI", "output"), ("4", "~{FAULT}", "open_collector")],
        [("11", "VM", "power_in"), ("12", "VCP", "passive"), ("13", "CPH", "passive"), ("14", "CPL", "passive"), ("8", "OUT1", "output"),
         ("10", "OUT2", "output"), ("9", "PGND", "power_in"), ("15", "GND", "power_in"), ("17", "PAD", "power_in")],
        "Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.66x2.46mm", "DRV8876 3.5 A H-bridge with current sense output", width=12.7),
    # ---- the motor boards (Prompt 19), each pinout from its datasheet's table and checked against EasyEDA's symbol ----
    # DRV8251ADDAR (TI, HSOP-8, Table 6-1): 1 IPROPI, 2 IN2, 3 IN1, 4 VREF, 5 VM, 6 OUT1, 7 GND, 8 OUT2, 9 the thermal pad
    box("DRV8251A", "U", [("3", "IN1", "input"), ("2", "IN2", "input"), ("4", "VREF", "input"), ("1", "IPROPI", "output")],
        [("5", "VM", "power_in"), ("6", "OUT1", "output"), ("8", "OUT2", "output"), ("7", "GND", "power_in"), ("9", "PAD", "power_in")],
        "Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm", "DRV8251A 4.1 A H-bridge with current sense, HSOP-8", width=12.7),
    # TCA0372DWR2G (onsemi, SOIC-16W, case 751G): 1 VCC, 2 OUT B, 7 -IN B, 8 +IN B, 9 +IN A, 10 -IN A, 16 OUT A, 4 5 12 13
    # VEE/GND (joined inside), 3 6 11 14 15 NC
    box("TCA0372", "U", [("9", "+INA", "input"), ("10", "-INA", "input"), ("8", "+INB", "input"), ("7", "-INB", "input"),
                         ("4", "GND", "power_in"), ("5", "GND", "power_in"), ("12", "GND", "power_in"), ("13", "GND", "power_in")],
        [("1", "VCC", "power_in"), ("16", "OUTA", "output"), ("2", "OUTB", "output"), ("3", "NC", "no_connect"), ("6", "NC", "no_connect"),
         ("11", "NC", "no_connect"), ("14", "NC", "no_connect"), ("15", "NC", "no_connect")],
        "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm", "TCA0372 dual 1 A power op amp, SOIC-16W", width=12.7),
    # TPS28225DR (TI, SOIC-8, "Terminal Functions"): 1 UGATE, 2 BOOT, 3 PWM, 4 GND, 5 LGATE, 6 VDD, 7 EN/PG, 8 PHASE
    box("TPS28225", "U", [("3", "PWM", "input"), ("7", "EN/PG", "bidirectional"), ("6", "VDD", "power_in"), ("4", "GND", "power_in")],
        [("2", "BOOT", "passive"), ("1", "UGATE", "output"), ("8", "PHASE", "passive"), ("5", "LGATE", "output")],
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TPS28225 synchronous buck gate driver, SOIC-8", width=12.7),
    # NCE6020AK and any N-MOSFET in TO-252 (KiCad's TO-252-2: pads 1 and 3 the leads, 2 the tab): 1 G, 2 D, 3 S
    box("NMOS_DPAK", "Q", [("1", "G", "input")], [("2", "D", "passive"), ("3", "S", "passive")],
        "Package_TO_SOT_SMD:TO-252-2", "N-channel MOSFET, TO-252 (G 1, D 2 and the tab, S 3)", width=7.62),
    # DC-005-5A-2.0 barrel jack (XKB's drawing): 1 the centre pin, 2 the sleeve, 3 the switch (made to the sleeve with no plug in)
    box("BARREL3", "J", [("1", "PIN", "passive")], [("2", "SLEEVE", "passive"), ("3", "SW", "passive")],
        "amod:BarrelJack_DC-005-5A_Horizontal", "5.5 / 2.1 mm barrel jack with a switch pin", width=10.16),
    # INA828IDR (TI, SOIC-8): 1 RG, 2 -IN, 3 +IN, 4 -VS, 5 REF, 6 OUT, 7 +VS, 8 RG
    box("INA828", "U", [("3", "+IN", "input"), ("2", "-IN", "input"), ("1", "RG", "passive"), ("8", "RG", "passive"), ("5", "REF", "input")],
        [("7", "+VS", "power_in"), ("6", "OUT", "output"), ("4", "-VS", "power_in")],
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "INA828 instrumentation amplifier, SOIC-8", width=10.16),
    # LSM6DSOTR (ST, LGA-14, Table 1): 1 SDO/SA0, 2 SDx, 3 SCx, 4 INT1, 5 VDDIO, 6 GND, 7 GND, 8 VDD, 9 INT2, 10 OCS_Aux,
    # 11 SDO_Aux, 12 CS, 13 SCL/SPC, 14 SDA/SDI
    box("LSM6DSO", "U", [("12", "CS", "input"), ("13", "SPC", "input"), ("14", "SDI", "input"), ("1", "SDO", "tri_state"), ("4", "INT1", "output"),
                         ("9", "INT2", "output")],
        [("8", "VDD", "power_in"), ("5", "VDDIO", "power_in"), ("2", "SDX", "passive"), ("3", "SCX", "passive"), ("10", "OCS_AUX", "passive"),
         ("11", "SDO_AUX", "passive"), ("6", "GND", "power_in"), ("7", "GND", "power_in")],
        "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y", "LSM6DSO six-axis IMU, LGA-14", width=12.7),
    # ADEX-10L+ (Mini-Circuits, case CD542; datasheet "Pin Connections"): 6 LO, 3 RF, 2 IF, 1 4 5 ground
    box("ADEX10L", "U", [("6", "LO", "passive"), ("3", "RF", "passive")],
        [("2", "IF", "passive"), ("1", "GND", "power_in"), ("4", "GND", "power_in", "stack"), ("5", "GND", "power_in", "stack")],
        "amod:MiniCircuits_CD542_ADEX-10L", "ADEX-10L+ double-balanced diode-ring mixer, 10-1000 MHz, LO +4 dBm, case CD542", width=10.16),
    # HHM22137A1 (TDK, 1.6 x 0.8, 6 pads; specification "Terminal functions"): 1 output, 2 ground, 3 input, 4 monitor (coupled)
    # output, 5 ground, 6 the 50 ohm termination port (isolated)
    box("HHM22137", "U", [("3", "IN", "passive"), ("6", "ISO", "passive")],
        [("1", "OUT", "passive"), ("4", "CPL", "passive"), ("2", "GND", "power_in"), ("5", "GND", "power_in", "stack")],
        "amod:Coupler_1608-6P_HHM22137A1", "HHM22137A1 directional coupler, 0.6-3.5 GHz, about 25 dB, 1.6 x 0.8 mm", width=10.16),
    # PE43711 (pSemi DOC-84940-2 Table 9): 1 C0.25, 2 VDD, 3 P/S, 4 6-13 15 GND, 5 RF1, 14 RF2, 16 LE, 17 CLK, 18 SI, 19 C16, 20 C8,
    # 21 C4, 22 C2, 23 C1, 24 C0.5, 25 the exposed pad (ground)
    box("PE43711", "U", [("5", "RF1", "passive"), ("18", "SI", "input"), ("17", "CLK", "input"), ("16", "LE", "input"), ("3", "P/S", "input"),
                         ("2", "VDD", "power_in"), ("1", "C0.25", "input"), ("24", "C0.5", "input"), ("23", "C1", "input")],
        [("14", "RF2", "passive"), ("22", "C2", "input"), ("21", "C4", "input"), ("20", "C8", "input"), ("19", "C16", "input"),
         ("4", "GND", "power_in"), ("6", "GND", "power_in", "stack"), ("7", "GND", "power_in", "stack"), ("8", "GND", "power_in", "stack"),
         ("9", "GND", "power_in", "stack"), ("10", "GND", "power_in", "stack"), ("11", "GND", "power_in", "stack"), ("12", "GND", "power_in", "stack"),
         ("13", "GND", "power_in", "stack"), ("15", "GND", "power_in", "stack"), ("25", "GND", "power_in", "stack")],
        "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm", "PE43711 7-bit RF digital step attenuator, 9 kHz-6 GHz, 31.75 dB in 0.25 dB", width=12.7),
    # ADP-2-1+ (Mini-Circuits, case CD636; "Pin Connections"): 1 SUM, 3 port 1, 4 port 2, 6 ground; 2 and 5 joined outside, not grounded
    box("ADP2_1", "U", [("1", "S", "passive"), ("2", "TIE", "passive"), ("6", "GND", "power_in")],
        [("3", "1", "passive"), ("4", "2", "passive"), ("5", "TIE", "passive")],
        "amod:MiniCircuits_CD636_ADP-2-1", "ADP-2-1+ 2-way 0 degree splitter, 0.5-400 MHz", width=10.16),
    # Mini-Circuits AT224 transformers (TC1-1TG2+, TC4-1W+; "Pin Connections"): 6 primary dot, 4 primary, 1 secondary dot, 3 secondary, 2 centre tap
    box("XFMR_CT", "T", [("6", "P.", "passive"), ("4", "P", "passive")], [("1", "S.", "passive"), ("2", "CT", "passive"), ("3", "S", "passive")],
        "amod:MiniCircuits_AT224_5P", "RF transformer with a centre-tapped secondary, Mini-Circuits case AT224", width=7.62),
    # SMS7630-006LF (Skyworks, SOT-23 "reverse series pair"): pin 2 anode -> pin 3 (the joint) -> pin 1 cathode
    box("SMS7630_006", "D", [("2", "A", "passive"), ("3", "AK", "passive")], [("1", "K", "passive")],
        "Package_TO_SOT_SMD:SOT-23", "SMS7630-006LF zero-bias Schottky pair in series: 2 A, 3 the joint, 1 K", width=7.62),
    # LFCN-1000+ (Mini-Circuits, FV1206): 1 RF in, 3 RF out, 2 and 4 ground
    box("LFCN", "FL", [("1", "IN", "passive"), ("2", "GND", "power_in")], [("3", "OUT", "passive"), ("4", "GND", "power_in")],
        "amod:Filter_LTCC_1206_LFCN", "LFCN-series LTCC low-pass filter, 1206", width=10.16),
    # LFB2H2G45SG7A158 2.45 GHz LTCC (Murata, 2.5 x 2.0, 4 pads; the LFB2H_SG7 series sheet p.1): 4 IN, 2 OUT, 1 / 3 ground
    box("LTCC2G4", "FL", [("4", "IN", "passive"), ("1", "GND", "power_in")], [("2", "OUT", "passive"), ("3", "GND", "power_in")],
        "amod:Filter_LTCC_2520_LFB2H", "2.4-2.5 GHz LTCC band-pass filter, 2.5 x 2.0 mm", width=10.16),
]

def main():
    text = ['(kicad_symbol_lib (version 20241209) (generator "amod_gen_symbols") (generator_version "10.0")']
    for s in SYMBOLS:
        text.append(s)
    text.append(")")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("\n".join(text) + "\n")
    print("  wrote %s (%d symbols)" % (os.path.relpath(OUT), len(SYMBOLS)))


if __name__ == "__main__":
    main()
