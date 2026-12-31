"""Shared tables for the pin audit of rev B's nine boards (scripts/check_pins.py).  Not a board config: each <board>.py execs this file and builds PARTS from COMMON_PARTS.

    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

Sources.  '<name>.txt:<line> "quote"' is `pdftotext -layout` of ~/pcbs/AMOD-and-RFMOD/datasheets/<name>.pdf, except:
  fetched_<part>.txt  = pdftotext -layout of the manufacturer's PDF, fetched 2026-11-16:
                        TI  https://www.ti.com/lit/ds/symlink/<part>.pdf (opa810, ina240, opa2197, tps28225, tlc555,
                            tlv757p, drv8311, drv8251a, sn74lvc1g79, sn74lvc1g17);
                        onsemi https://www.onsemi.com/download/data-sheet/pdf/tca0372-d.pdf;
                        AOS https://www.aosmd.com/res/datasheets/AO3400A.pdf, .../AO3401A.pdf
  other_<name>.txt    = the same part's data sheet text already in another project
                        (~/OpticsPCBs/ECP5-2ADC-2DAC/docs/datasheets/txt/, ~/pcbs/OWLternatingCurrent/datasheets/txt/,
                        pdftotext of ~/pcbs/GPiBridge/datasheets/KT-0805G_C2297.pdf, ~/OpticsPCBs/GPSDO-PYNQ-Z2/datasheets/SMAJ.pdf)
  MEMORY              = not checked against a data sheet (none could be fetched); counted in PIN_AUDIT.md.

Ranges are the recommended operating conditions.  Where a part's limit is on its TOTAL supply (an op amp's V+ - V-),
the per-pin range below is that limit translated to one pin, given the rail on the other pin; the arithmetic is in
the comment.  Each translation names the rail it assumed, so a part on other rails needs its own table (rename()).
"""
import sys

# ---- the rails every USB-powered board shares, derived from their sources ---------------------------------------
# +5V   USB-C VBUS through F101 (2 A fuse).  Source: USB 2.0 7.2.1 / Type-C vSafe5V, 4.75-5.25 V at the source's
#       receptacle (MEMORY: the USB spec is not on disk; the TYPE-C-31-M-12 data sheet gives no voltage).  Less an
#       allowance of 0.10 V for the cable, the connector and the fuse at the board's few hundred mA: 4.65-5.25 V.
#       (A board with every tile on draws up to ~0.9 A (IQ-MOD, RF-MOD); the PTC alone (MF-MSMF200, R1max 0.080 ohm)
#       then drops ~70 mV and a cable more, so 4.65 V is the light-load minimum, not the worst case: PIN_AUDIT.md.)
#       No bring-up measurement exists (bringup/STATUS.md 2026-11-15: no board powered).
# -5V   rev B: LM2776 OUT = -(VIN) less ROUT x IL.  ROUT is 2.5 ohm typical (LM2776_ti.txt:234) and has no maximum in the
#       data sheet, so twice that is taken here; IL is at most 60 mA (AMOD-A with every tile on, PIN_AUDIT.md 1):
#       -5.25 V unloaded to -(4.65 - 5 x 0.060) = -4.35 V.
# +3V3  TPS7A2033PDBVR (fixed 3.3 V): +-1.5 % (TPS7A20.txt:279-280, DBV, VOUT >= 2.8 V) = 3.2505-3.3495 V;
#       that tolerance's conditions already span IOUT = 1-300 mA and VIN to 6.0 V (TPS7A20.txt:275-280), so it
#       includes load and line regulation: 3.2505-3.3495 V.  Its input +5V >= 4.65 V is 1.35 V above 3.3 V, far
#       above the 145 mV dropout (TPS7A20.txt, VDO DBV 2.5 V <= VOUT < 5.5 V).
#       (Corrected 2026-11-16 after the IQ-MOD and RF-MOD runs: this first added 19 mV of load regulation to both
#       ends, which made every LDO's OUT pin fail its own table; a table mistake, not a finding.)
# A tile's switched rail (/<t>_VS): an AO3401A P-FET from +5V (or +3V3) whose gate a slide switch grounds; the
#       FET's drop is Rds(on) x I, a few mV at a tile's tens of mA (fetched_ao3401a.txt:12 "RDS(ON) (at VGS =-4.5V)
#       < 60mW"), so the switched rail is given its source rail's range less 0.01 V.
RAIL_5V = (4.65, 5.25)
RAIL_N5V = (-5.25, -4.35)
RAIL_3V3 = (3.2505, 3.3495)
RAILS_BASE = {'GND': (0.0, 0.0), '+5V': RAIL_5V, '-5V': RAIL_N5V, '+3V3': RAIL_3V3}


def switched(src):
    """A tile rail behind an AO3401A from rail range `src` (see above)."""
    return (round(src[0] - 0.01, 3), src[1])


def rename(mapping):
    """The engine keys PARTS by the netlist's value, so two different parts with one value (RF-MOD's '3.3V' is both a
    TPS7A2033 and a TLV75733), or one part on two supply schemes, cannot both be tabled.  This wraps the engine's
    read_netlist so the listed refs read with a new value; the config's PARTS then has a table for each.  The
    netlist itself is not changed.  mapping: {ref: new value}."""
    eng = sys.modules['__main__']
    orig = eng.read_netlist

    def read(path):
        comps, nets, pins = orig(path)
        for ref, val in mapping.items():
            if ref not in comps:
                raise SystemExit('rename(): %s is not in the netlist' % ref)
            comps[ref] = dict(comps[ref], value=val)
        return comps, nets, pins
    eng.read_netlist = read


G = 'GND'  # ground pins: (name, 0, 0, src)

# ---- the parts several boards share ------------------------------------------------------------------------------
_TPS7A2033 = {   # TPS7A2033PDBVR, SOT-23-5 (DBV)
    '1': ('IN', 1.6, 6.0, 'TPS7A20.txt:166 "IN 4 1 I" (SOT-23 pin 1); :230 "VIN Input supply voltage 1.6 6.0 V"'),
    '2': ('GND', 0, 0, 'TPS7A20.txt:181 "GND 2 2 - Common ground."'),
    '3': ('EN', 0.9, 6.0, 'TPS7A20.txt:178 "EN 3 3 I"; :231 "VEN Enable input voltage 0 6.0 V"; :376 "VEN(HI) High input threshold 0.9 V" (tied high: must exceed 0.9 V)'),
    '4': ('NC', None, None, 'TPS7A20.txt:182 "N/C - 4 - No internal electrical connection."'),
    '5': ('OUT', 3.2505, 3.3495, 'TPS7A20.txt:172 "OUT 1 5 O"; :275-280 "IOUT = 1 mA to 300 mA, -1.5 1.5 % ... VOUT >= 2.8 V (DBV package)"; 3.3 V +-1.5 % (the rail on OUT must be what a TPS7A2033 makes)'),
}

COMMON_PARTS = {
    'LM2776': {  # LM2776DBVR, SOT-23-6 (rev B's inverter)
        '1': ('VOUT', -5.5, -2.7, 'LM2776_ti.txt:147 "1 VOUT Output/Power Negative voltage output."; the input range below, inverted'),
        '2': ('GND', 0, 0, 'LM2776_ti.txt:148 "2 GND Ground Power supply ground input."'),
        '3': ('VIN', 2.7, 5.5, 'LM2776_ti.txt:149 "3 VIN Input/Power"; :198 "Input voltage 2.7 5.5 V"'),
        '4': ('EN', 1.2, 5.5, 'LM2776_ti.txt:151 "4 EN Input ... tie this pin high (EN = 1) for normal operation"; :231 "Normal operation 1.2"'),
    },
    'LM74700': {  # LM74700QDBVRQ1, SOT-23-6: the ideal diode into VMOT (AMOD-M) and VM (PhMOD)
        '2': ('GND', 0, 0, 'LM74700QDBVRQ1_C2941042.txt:166 "2 GND G Ground pin"'),
        '3': ('EN', 2.6, 60, 'LM74700QDBVRQ1_C2941042.txt:167 "3 EN I ... Can be connected to ANODE for always ON operation"; :322 "V(EN_IH) Enable input high threshold 1.06 2 2.6"'),
        '6': ('ANODE', 4, 60, 'LM74700QDBVRQ1_C2941042.txt:171 "6 ANODE I"; :312 "V(ANODE) Operating input voltage 4 60 V"'),
    },
    'CD74HC4053': {  # CD74HC4053PWR, TSSOP-16, VCC on +3V3 and VEE on -5V: VCC - VEE 7.60-8.60 V, inside 2-10 V (:453)
        '6': ('E', 0, 0, 'CD74HC4053_ti.txt:254 "!E 6 I Enable Channels (Active Low)" (tied to GND: on)'),
        '7': ('VEE', -6, 0, 'CD74HC4053_ti.txt:256 "VEE 7 Negative power input"; :458 "VEE ... CD74HC types 0 -6 V"; :453 "VCC - VEE 2 10 V"'),
        '8': ('GND', 0, 0, 'CD74HC4053_ti.txt:224 "GND 8"'),
        '16': ('VCC', 2, 6, 'CD74HC4053_ti.txt:446 "Supply voltage range" (CD74HC types, 2 to 6 V); :453 "VCC - VEE 2 10 V"'),
    },
    'TLV9061': {  # TLV9061IDBVR, SOT-23-5, single supply
        '2': ('V-', 0, 0, 'TLV9061_ti.txt:218 "V- 2 Negative (low) supply or ground (for single-supply operation)"'),
        '5': ('V+', 1.8, 5.5, 'TLV9061_ti.txt:219 "V+ 5 Positive (high) supply"; :590 "VS Supply voltage 1.8 5.5 V"'),
    },
    'OPA365': {  # OPA365AIDBVR, SOT-23-5, single supply
        '2': ('V-', 0, 0, 'OPA365AIDBVR_C96626.txt:159 "V- 4 2 Negative (lowest) power supply" (SOT-23 pin 2)'),
        '5': ('V+', 2.2, 5.5, 'OPA365AIDBVR_C96626.txt:160 "V+ 7 5 Positive (highest) power supply"; :233 "Power supply voltage, (V+) - (V-) 2.2 5.5 V"'),
    },
    '3.3V': _TPS7A2033,          # TPS7A2033PDBVR (every '3.3V' but RF-MOD's U1302, which the rf_mod config renames)
    'TPS7A2033': _TPS7A2033,     # AMOD-C U202, the same part under its own name
    'OPA810': {  # OPA810IDBVR, SOT-23-5, split supply: V- on -5V (-5.25..-4.35), V+ on a 5 V tile rail (4.64..5.25)
        '2': ('VS-', 5.25 - 27, 4.64 - 4.75, 'fetched_opa810.txt:165 "VS- 4 2 Power Negative power-supply pin"; :211 "VS Total supply voltage 4.75 27 V": with VS+ on a 4.64-5.25 V rail, VS- must be within (5.25-27)..(4.64-4.75) V'),
        '5': ('VS+', 4.75 - 4.35, 27 - 5.25, 'fetched_opa810.txt:166 "VS+ 7 5 Power Positive power-supply pin"; :211 "VS Total supply voltage 4.75 27 V": with VS- on -5V (-5.25..-4.35 V), VS+ must be within (4.75-4.35)..(27-5.25) V'),
    },
    'OPA810/single': {  # OPA810IDBVR with VS- on GND (configs rename these instances)
        '2': ('VS-', 0, 0, 'fetched_opa810.txt:165 "VS- 4 2 Power Negative power-supply pin" (on GND)'),
        '5': ('VS+', 4.75, 27, 'fetched_opa810.txt:166 "VS+ 7 5 Power"; :211 "VS Total supply voltage 4.75 27 V" (VS- = 0 V)'),
    },
    'TLV3501': {  # TLV3501AIDBVR, SOT-23-6; V- on GND on every board
        '2': ('V-', 0, 0, 'TLV3501AIDBVR_C193413.txt:148 "V- 4 2 - Negative (lowest) power supply" (on GND)'),
        '4': ('V+', 2.7, 5.5, 'TLV3501AIDBVR_C193413.txt:149 "V+ 7 4 - Positive (highest) power supply"; :300 "VS Specified voltage 2.7 5.5 V"'),
        '6': ('SHDN', 0, 0, 'TLV3501AIDBVR_C193413.txt:147 "SHDN 8 6"; :637 "When the TLV3501 shutdown feature is not used, connect the shutdown pin to the most negative supply"'),
    },
    'OPA847': {  # OPA847IDBVT, SOT23-6, +-5 V: +VS on a tile rail, -VS on -5V
        '2': ('-VS', -6.0, -2.5, 'OPA847IDBVR_C160422.txt:137 "-VS 2 5 DIS" (SOT23-6 pin 2 = -VS); :217 "Maximum Operating Voltage +-6 V"; :1394-1395 "bipolar supply range from +-2.5V to +-6.0V"'),
        '5': ('DIS', 3.95, 6.0, 'OPA847IDBVR_C160422.txt:222 "POWER-DOWN (disabled low) (Pin 8 on SO-8; Pin 5 on SOT23-6)"; :224 "On Voltage (enabled high or floated) 3.5 3.75 3.85 3.95 V min"'),
        '6': ('+VS', 2.5, 6.0, 'OPA847IDBVR_C160422.txt:134 "Output 1 6 +VS"; :217 "Maximum Operating Voltage +-6 V"; :1394-1395 "+-2.5V to +-6.0V"'),
    },
    'OPA2171': {  # OPA2171AIDR, SO-8, +-5 V
        '4': ('V-', 5.25 - 36, 4.64 - 2.7, 'OPA2171AIDR_C40904.txt:279 "V- 4 5 +IN B"; :191 "Specified voltage range VS +2.7 +36 V": with V+ on +5V (4.64..5.25), V- within (5.25-36)..(4.64-2.7) V'),
        '8': ('V+', 2.7 - 4.35, 36 - 5.25, 'OPA2171AIDR_C40904.txt:273 "OUT A 1 8 V+"; :191 "Specified voltage range VS +2.7 +36 V": with V- on -5V (-5.25..-4.35), V+ within (2.7-4.35)..(36-5.25) V'),
    },
    'INA181': {  # INA181A1IDBVR, SOT-23-6
        '2': ('GND', 0, 0, 'INA181A1IDBVR_C2058943.txt:221 "GND 2 Analog Ground"'),
        '6': ('VS', 2.7, 5.5, 'INA181A1IDBVR_C2058943.txt:230 "VS 6 Analog Power supply, 2.7 V to 5.5 V"; :368 "VS Operating supply voltage 2.7 5 5.5 V"'),
    },
    'DRV5055': {  # DRV5055A3QDBZR, SOT-23 (DBZ)
        '1': ('VCC', 4.5, 5.5, 'DRV5055A3QDBZR_C266128.txt:148 "VCC 1 1 - Power supply"; :193-195 ROC "VCC Power supply voltage 3 3.63 / 4.5 5.5 V" (two isolated ranges; the 5 V one applies on +5V)'),
        '3': ('GND', 0, 0, 'DRV5055A3QDBZR_C266128.txt:151 "GND 3 2 - Ground reference"'),
    },
    'QRE1113': {  # QRE1113GR: LED and phototransistor, no supply pin; the cathode is listed so the IC is tabled
        '2': ('K', 0, 0, 'QRE1113GR_C232862.txt:12 "Pin 2: Cathode" (on GND)'),
    },
    'TPS22917': {  # TPS22917DBVR, SOT-23-6
        '1': ('VIN', 1.0, 5.5, 'TPS22917DBVR_C2681320.txt:149 "1 VIN I Switch input"; :209 "VIN Input voltage 1 5.5 V"'),
        '2': ('GND', 0, 0, 'TPS22917DBVR_C2681320.txt:150 "2 GND - Device ground"'),
        '6': ('VOUT', 0, 5.5, 'TPS22917DBVR_C2681320.txt:162 "6 VOUT O Switch output"; :210 "VOUT Output voltage 0 5.5 V"'),
    },
}

_MX = 'MAX2871.txt:104 "Supply Voltage 3 3.3 3.6 V"'
_MXG = lambda n, line: (n, 0, 0, 'MAX2871.txt:%d "%s" (ground)' % (line, n))
COMMON_PARTS['MAX2871'] = {  # MAX2871ETJ+, TQFN-32 (IQ-MOD U302, RF-MOD U1002)
    '4': ('CE', 1.5, 3.6, 'MAX2871.txt:745 "4 CE Chip Enable. A logic-low powers the part down"; :215 "Input Logic-Level High VIH 1.5 V"; :82 "All Other Pins to GND_ -0.3V to VCC_ + 0.3V"'),
    '6': ('VCC_CP', 3.0, 3.6, 'MAX2871.txt:749 "6 VCC_CP Power Supply for Charge Pump"; ' + _MX),
    '8': _MXG('GND_CP', 751), '9': _MXG('GND_PLL', 752),
    '10': ('VCC_PLL', 3.0, 3.6, 'MAX2871.txt:753 "10 VCC_PLL Power Supply for PLL"; ' + _MX),
    '11': _MXG('GND_RF', 754),
    '16': ('VCC_RF', 3.0, 3.6, 'MAX2871.txt:778 "16 VCC_RF Power Supply for RF Output and Dividers"; ' + _MX),
    '17': ('VCC_VCO', 3.0, 3.6, 'MAX2871.txt:780 "17 VCC_VCO VCO Power Supply"; ' + _MX),
    '18': _MXG('GND_VCO', 781), '21': _MXG('GND_TUNE', 785),
    '26': ('RFOUT_EN', 1.5, 3.6, 'MAX2871.txt:795 "26 RFOUT_EN RF Output Enable. A logic-low disables the RF outputs."; :215 VIH 1.5 V; :82 abs max VCC_ + 0.3 V'),
    '27': _MXG('GND_DIG', 796),
    '28': ('VCC_DIG', 3.0, 3.6, 'MAX2871.txt:797 "28 VCC_DIG Power Supply for Digital Circuitry"; ' + _MX),
    '31': _MXG('GND_SD', 803),
    '32': ('VCC_SD', 3.0, 3.6, 'MAX2871.txt:806 "32 VCC_SD Power Supply for Sigma-Delta Modulator"; ' + _MX),
    '33': ('EP', 0, 0, 'MAX2871.txt:808 "EP Exposed Pad. Connect to board ground."'),
}
COMMON_PARTS['QPL9547'] = {  # QPL9547TR7, DFN-8 2x2 (IQ-MOD U401, RF-MOD U501).  VDD enters through RF Out (pin 7) via a choke
    '3': ('NC (may be grounded)', 0, 0, 'QPL9547TR7_C5367093.txt:257 "3, 4, 5, 8 NC Not connected internally. This pin may be left floating or connected to ground."'),
    '4': ('NC (may be grounded)', 0, 0, 'QPL9547TR7_C5367093.txt:257 (as pin 3)'),
    '5': ('NC (may be grounded)', 0, 0, 'QPL9547TR7_C5367093.txt:257 (as pin 3)'),
    '6': ('SD', 0, 0.63, 'QPL9547TR7_C5367093.txt:253-255 "Shut Down ... If the pin is pulled to ground or driven with a voltage less than 0.63V, then the device will operate under LNA ON state."'),
    '7': ('RF_OUT/VDD', 3.15, 5.25, 'QPL9547TR7_C5367093.txt:256 "7 RF Out ... VDD supply pin."; :56 "Supply Voltage (VDD) +3.15 +5 +5.25 V" (the rail reached through the choke)'),
    '8': ('NC (may be grounded)', 0, 0, 'QPL9547TR7_C5367093.txt:257 (as pin 3)'),
    '9': ('GND (paddle)', 0, 0, 'QPL9547TR7_C5367093.txt:258-259 "Backside Paddle RF/DC GND"'),
}

COMPLETE = True
