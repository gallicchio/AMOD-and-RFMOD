"""Pin audit config: AMOD-and-RFMOD, AMOD-M (motors and actuators), rev A, not yet ordered (README line 12).
Data sheet sources: see _common.py (txt files in the 2026-11-16 scratch area, pdftotext -layout)."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_m.net')   # identical to a fresh kicad-cli export, 2026-11-16

RAILS = dict(RAILS_BASE)
RAILS.update({
    # VMOT (m2): the barrel jack J202 (5-16 V) through the SS34, and +5V through the ideal diode U201 + Q201 (LM74700,
    # IRLML0030, 40 mohm at 4.5 V).  Low end, USB alone at 2 A of motor: 4.75 V at the USB-C less the fuse's 80 mohm and the
    # FET's 40 mohm at 2 A = 4.51 V.  High end: the jack's 16 V with no diode drop credited (SMBJ16A D201 clamps transients).
    '/VMOT': (4.51, 16.0),
    # each tile's 5 V behind its AO3401A (Q301..Q1001, S on +5V, D on the net): switched() from +5V
    '/m3_VS': switched(RAIL_5V), '/m4_VS': switched(RAIL_5V), '/m5_VS': switched(RAIL_5V), '/m6_VS': switched(RAIL_5V),
    '/m8_VS': switched(RAIL_5V), '/m9_VS': switched(RAIL_5V), '/m10_VS': switched(RAIL_5V),
    # m3's encoder supply: U303 TPS7A2033 (fixed 3.3 V) from +5V, the common +3V3 derivation
    '/m3_E3V3': RAIL_3V3,
    # DRV8251A VREF dividers.  m3: R302 1.5k (m3_VS) / R301 1k (GND): x 0.400 (1 % parts: 0.3952..0.4048) of 4.64..5.25 V
    '/m3_VR': (round(0.3952 * 4.64, 3), round(0.4048 * 5.25, 3)),
    # m4: R402/R405 3.9k (m4_VS) / R401/R404 1k (GND): x 0.2041 (0.2009..0.2074) of 4.64..5.25 V
    '/m4_VRA': (round(0.2009 * 4.64, 3), round(0.2074 * 5.25, 3)),
    '/m4_VRB': (round(0.2009 * 4.64, 3), round(0.2074 * 5.25, 3)),
    # m7's INA181 REF: R711 1k (+5V) / R712 1k (GND): x 0.5 (0.495..0.505) of 4.65..5.25 V
    '/m7_RFN': (round(0.495 * 4.65, 3), round(0.505 * 5.25, 3)),
    # m8's TPS28225 EN/PG: R805 100k from m8_VS against the pin's 1 Mohm (fetched_tps28225.txt:146-147
    # "EN/PG ... with 1-MOhm impedance"): x 0.909 of 4.64..5.25 V when the PG FET is off
    '/m8_EN': (round(0.909 * 4.64, 3), round(0.909 * 5.25, 3)),
})

PARTS = dict(COMMON_PARTS)
PARTS['INA181'] = dict(COMMON_PARTS['INA181'], **{   # the common table plus the REF pin (a reference input)
    '5': ('REF', 0, 5.5, 'INA181A1IDBVR_C2058943.txt:320 "REF1 5 1 Analog input Channel 1 reference voltage, 0 to VS" (VS <= 5.5 V)')})
PARTS.update({
    'DRV8251A': {  # DRV8251ADDAR, HSOP-8 (DDA)
        '4': ('VREF', 0, 3.6, 'fetched_drv8251a.txt:163 "VREF 4 I"; :218 "VVREF Reference voltage VREF 0 3.6 V"'),
        '5': ('VM', 4.5, 48, 'fetched_drv8251a.txt:160 "VM 5 PWR"; :217 "VVM Power supply voltage VM 4.5 48 V"'),
        '7': ('GND', 0, 0, 'fetched_drv8251a.txt:153 "GND 7 PWR Device power ground."'),
        '9': ('PAD', 0, 0, 'fetched_drv8251a.txt:166 "PAD - Thermal pad. Connect to board ground."'),
    },
    'TCA0372': {  # TCA0372DWR2G, SOIC-16W.  The data sheet has no recommended-operating table: the upper bound is the
                  # absolute maximum (VCC to VEE 40 V) and it states no minimum supply, so the lower bound is 0.
        '1': ('VCC', 0, 40, 'fetched_tca0372.txt:33 "VCC 1 16 Output A"; :74 "Supply Voltage (from VCC to VEE) VS 40 V" (abs max; no minimum stated)'),
        '4': ('VEE/GND', 0, 0, 'fetched_tca0372.txt:38-40 "4 ... VEE/GND" (pins 4, 5, 12, 13)'),
        '5': ('VEE/GND', 0, 0, 'fetched_tca0372.txt:38-40 "5 ... VEE/GND"'),
        '12': ('VEE/GND', 0, 0, 'fetched_tca0372.txt:38-40 "12 ... VEE/GND"'),
        '13': ('VEE/GND', 0, 0, 'fetched_tca0372.txt:38-40 "13 ... VEE/GND"'),
        '3': ('NC', None, None, 'fetched_tca0372.txt:37 "NC 3 14 NC"'),
        '6': ('NC', None, None, 'fetched_tca0372.txt:42 "NC 6 11 NC"'),
        '11': ('NC', None, None, 'fetched_tca0372.txt:42 "NC 6 11 NC"'),
        '14': ('NC', None, None, 'fetched_tca0372.txt:37 "NC 3 14 NC"'),
        '15': ('NC', None, None, 'fetched_tca0372.txt:35 "Output B 2 15 NC"'),
    },
    'TPS28225': {  # TPS28225DR, SOIC-8
        '4': ('GND', 0, 0, 'fetched_tps28225.txt:149 "GND 4 4 - Ground pin."'),
        '6': ('VDD', 4.5, 8.0, 'fetched_tps28225.txt:168 "VDD 6 6 I Connect this pin to a 5-V bias supply"; :231 "VDD Input supply voltage 4.5 7.2 8 V"'),
        '7': ('EN/PG', 2.1, 13.2, 'fetched_tps28225.txt:146 "EN/PG 7 7 I/O"; :279 "Enable high rising threshold 1.7 2.1 V"; abs max VEN/PG 13.2 V (:192)'),
    },
    'INA128': {  # INA128UA/2K5, SOIC-8, +-5 V (dual supply)
        '4': ('V-', -18, -2.25, 'INA128UA_2K5_C22233.txt:152 "V- 4 Power Negative supply"; :207 "Dual-supply +-2.25 +-15 +-18"'),
        '5': ('REF', 0, 0, 'INA128UA_2K5_C22233.txt, pin functions: Ref 5, driven by a low impedance (on GND)'),
        '7': ('V+', 2.25, 18, 'INA128UA_2K5_C22233.txt:153 "V+ 7 Power Positive supply"; :207 "Dual-supply +-2.25 +-15 +-18"'),
    },
})

PASSTHRU = {}
SERIES_C = set()
PAIRS = [
    # m11 load cell: J1102 (HANDBOOK_amod_m.md m11 "1 E+ red, 2 E- black, 3 S- white, 4 S+ green") into the INA128
    ('m11 bridge S+ -> INA128 +IN', ('J1102', '4'), ('U1101', r'^\+_3'), ('U1101', r'^-_2')),
    ('m11 bridge S- -> INA128 -IN', ('J1102', '3'), ('U1101', r'^-_2'), ('U1101', r'^\+_3')),
    # m3 DC motor: J303 "1 M1 ... 6 M2" (HANDBOOK m3 Specs) from the DRV8251A, and V = (M1 - M2)/13: M1 on the OPA2171 B's +
    ('m3 motor pin 1 (M1) <- DRV8251A OUT1', ('J303', '1'), ('U301', r'^OUT1'), ('U301', r'^OUT2')),
    ('m3 motor pin 6 (M2) <- DRV8251A OUT2', ('J303', '6'), ('U301', r'^OUT2'), ('U301', r'^OUT1')),
    ('m3 M1 -> OPA2171 B + (V = (M1-M2)/13)', ('J303', '1'), ('U302', r'^\+'), ('U302', r'^-')),
    ('m3 M2 -> OPA2171 B - ', ('J303', '6'), ('U302', r'^-'), ('U302', r'^\+')),
    # m4 stepper: J403 "1 A+, 2 A-, 3 B+, 4 B- (each driver's OUT2 on its coil's + pin)" (HANDBOOK m4 Specs)
    ('m4 XH pin 1 (A+) <- U401 OUT2', ('J403', '1'), ('U401', r'^OUT2'), ('U401', r'^OUT1')),
    ('m4 XH pin 2 (A-) <- U401 OUT1', ('J403', '2'), ('U401', r'^OUT1'), ('U401', r'^OUT2')),
    ('m4 XH pin 3 (B+) <- U402 OUT2', ('J403', '3'), ('U402', r'^OUT2'), ('U402', r'^OUT1')),
    ('m4 XH pin 4 (B-) <- U402 OUT1', ('J403', '4'), ('U402', r'^OUT1'), ('U402', r'^OUT2')),
    # m7 (TCA0372 bridge) and the INA181 shunts are traced by reading in PIN_AUDIT.md: the walk passes through the
    # feedback resistors (R707, R708, R709) and the shunts (R505, R607, R710, R806), so both outputs / both inputs are
    # always reached and a walk cannot tell them apart.
]
