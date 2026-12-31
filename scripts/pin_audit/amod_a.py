"""Pin audit config: AMOD-A (~/pcbs/AMOD-and-RFMOD, rev A, not yet ordered per README line 12).
Netlist out/amod_a.net (2026-10-29 22:16:45, 4 s newer than hardware/amod_a.kicad_sch, and identical in parts, nets and
pin functions to a fresh kicad-cli export of that schematic on 2026-11-16).  Sources: see _common.py;
'<name>.txt:<line>' is pdftotext -layout of ~/pcbs/AMOD-and-RFMOD/datasheets/<name>.pdf.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_a.net')

RAILS = dict(RAILS_BASE)
RAILS.update({
    # every tile's VS: an AO3401A whose source is on +5V (Q201, Q301, Q401, Q501, Q701, Q801, Q901, Q1001, Q1101,
    # Q1201 pin 2 on +5V, drain pin 3 on the tile's VS) -> switched(+5V).  a8's VS also feeds the 30 ohm heater
    # (R801 + R802, 5 V / 30 ohm = 167 mA): 167 mA x 50 mohm = 8 mV, inside switched()'s 10 mV.
    **{'/a%d_VS' % t: switched(RAIL_5V) for t in (2, 3, 4, 5, 7, 8, 9, 10, 11, 12)},
    # a6's VS: Q601's source (pin 2) is on +3V3 -> switched(+3V3)
    '/a6_VS': switched(RAIL_3V3),
    # a9 (rev B).  Carriers: R909 3.3k from a9_VS, R910 2k to GND, 24 uA of base current: 1.71-1.99 V.  Signals: R911 4.7k
    # from -5V, R912 1k to GND, 24 uA: -0.95..-0.74 V.  Both are the pairs' AC ground, so the walks stop there.
    '/a9_CB': (1.71, 1.99),
    '/a9_SB': (-0.95, -0.74),
    # a9's BIAS (MC1496 pin 5): R904 3.9k to GND.  I5 = (|VEE| - 0.75) / (3.9k + 500) (MC1496DR2G_C7295.txt:208-211) =
    # 0.82-1.02 mA at -4.35..-5.25 V: -3.99..-3.19 V.
    '/a9_BIAS': (-3.99, -3.19),
})

PARTS = dict(COMMON_PARTS)
PARTS.update({
    '74HC4046A': {  # 74HC4046APW-Q100J (Nexperia), TSSOP-16
        '16': ('VCC', 3.0, 6.0, '74HC4046APW-Q100J_C546981.txt:226 "VCC 16 supply voltage"; :574 "VCC supply voltage 3.0 5.0 6.0 V" (VCO used)'),
        '8': ('GND', 0, 0, '74HC4046APW-Q100J_C546981.txt:218 "GND 8 ground (0 V)"'),
        '5': ('INH', 0, 0, '74HC4046APW-Q100J_C546981.txt:215 "INH 5 inhibit input"; :263-264 "A LOW-level at the inhibit input (pin INH) enables the VCO and demodulator" (tied to GND)'),
    },
    'TMP235': {  # TMP235A4DBZR, SOT-23 (DBZ)
        '1': ('VDD', 2.3, 5.5, 'TMP235A4DBZR_C2868809.txt:172 "VDD 1 4 I Positive supply input"; :212 "Input voltage (TMP235) 2.3 5.5"'),
        '3': ('GND', 0, 0, 'TMP235A4DBZR_C2868809.txt:168 "GND 3 2 Ground Power supply ground."'),
    },
    'MC1496': {  # MC1496DR2G, SOIC-14 (same pin connections as the PDIP)
        # No recommended-operating table: characterized at VCC 12 V, VEE -8 V, I5 1 mA (line 121).  Its bias rules
        # (lines 225-227) follow VEE here, because signals and pin 5 are both made from it:
        #   V(1,4) - V(5) = (0.886 |VEE| - 0.665) - (0.175 |VEE| + 0.02) = 0.711 |VEE| - 0.685 >= 2.7 V  ->  |VEE| >= 4.76 V.
        # 30 V absolute maximum on each difference (line 97) bounds it below.
        '14': ('VEE', -30.0, -4.76, 'MC1496DR2G_C7295.txt:24 "14 VEE"; :227 "30 Vdc >= [(V1, V4) - (V5)] >= 2.7 Vdc"; :208-211 I5 = (|VEE| - 0.75)/(R5 + 500), R5 from pin 5 to ground'),
        # pin 5 must stand at least 0.75 V over VEE for any current at all (rev A's stood at VEE)
        '5': ('BIAS', -4.5, 0, 'MC1496DR2G_C7295.txt:30 "Bias 5"; :208-211 "I5 = (V- - 0.75)/(R5 + 500) where R5 is the resistor between Pin 5 and ground"'),
    },
    'DRV8837': {  # DRV8837DSGR, WSON-8 (DSG) + PPAD
        '1': ('VM', 0, 11, 'DRV8837DSGR_C39159.txt:167 "VM 1 PWR Motor power supply"; :215 "VM Motor power supply voltage range 0 11 V"'),
        '8': ('VCC', 1.8, 7, 'DRV8837DSGR_C39159.txt:164 "VCC 8 PWR Logic Power supply"; :216 "VCC Logic power supply voltage range 1.8 7 V"'),
        '4': ('GND', 0, 0, 'DRV8837DSGR_C39159.txt:161 "GND 4 PWR Device ground"'),
        '9': ('PPAD (GND)', 0, 0, 'DRV8837DSGR_C39159.txt:141-142 "OUT1 2 GND 7 nSLEEP (PPAD)": the thermal pad is GND'),
        # nSLEEP tied to VCC: VIH max 0.5 x VCC (5.25 V -> 2.63 V), VLOGIC <= 5.5 V
        '7': ('nSLEEP', 2.63, 5.5, 'DRV8837DSGR_C39159.txt:175 "nSLEEP 7 I ... logic high for normal operation"; :288 "VIH ... 0.5 x VCC"; :219 "VLOGIC Logic level input voltage 0 5.5 V"'),
    },
    'PAM8302A': {  # PAM8302AASCR, MSOP-8 (pin assignment is a picture on page 1: 1 SD#, 2 NC, 3 IN+, 4 IN-, 5 VO+, 6 VDD, 7 GND, 8 VO-; read from the rendered page)
        '6': ('VDD', 2.0, 5.5, 'PAM8302AASCR_C113367.txt:74-75 typical application "VDD 6"; :160 "Supply Voltage Range VDD 2.0 5.5 V"'),
        '7': ('GND', 0, 0, 'PAM8302AASCR_C113367.txt:84-85 typical application "7 GND"'),
        '1': ('SD#', 1.2, 5.5, 'PAM8302AASCR_C113367.txt:82 typical application "SD 1"; :191 "SHD Input High VSH 1.2"; :124 "Input Voltage -0.3 to VDD +0.3" (tied to VDD: on)'),
        '2': ('NC', None, None, 'PAM8302AASCR_C113367.pdf page 1 pin assignment (picture) "NC 2"'),
    },
})

# Pairs and stage signs, connector to chip.  Expect / forbid regexes match the netlist's pin function (KiCad 10
# suffixes it with _<pin>).  Series capacitors that carry the signal:
SERIES_C = {'C501', 'C701', 'C901', 'C902', 'C906', 'C1103', 'C1201', 'C1207'}
PAIRS = [
    # every op-amp tile: the input jack reaches the non-inverting input (the handbook's gains are all non-inverting)
    ('a2 IN -> OPA810 +IN', ('J201', '1'), ('U201', r'^\+IN'), ('U201', r'^-IN')),
    ('a3 IN -> OPA810 +IN', ('J301', '1'), ('U301', r'^\+IN'), ('U301', r'^-IN')),
    ('a4 IN -> OPA847 +IN', ('J401', '1'), ('U401', r'^\+IN'), ('U401', r'^-IN')),
    ('a5 HB100 IF -> OPA810 +IN', ('J502', '2'), ('U501', r'^\+IN'), ('U501', r'^-IN')),
    ('a10 IN -> OPA810 +IN', ('J1001', '1'), ('U1001', r'^\+IN'), ('U1001', r'^-IN')),
    ('a10 X -> follower +IN', ('J1003', '1'), ('U1002', r'^\+IN'), ('U1002', r'^-IN')),
    ('a11 RX -> OPA810 +IN', ('J1103', '1'), ('U1102', r'^\+IN'), ('U1102', r'^-IN')),
    ('a12 MIC -> OPA810 +IN', ('J1204', '1'), ('U1202', r'^\+IN'), ('U1202', r'^-IN')),
    # a6: the input and the host's feedback bit sum into the comparator's + input; the reference on -
    ('a6 IN -> TLV3501 +', ('J601', '1'), ('U601', r'^\+'), ('U601', r'^-')),
    # a9 Gilbert cell: the signal, carrier and output pairs
    ('a9 RF -> MC1496 SIG+', ('J901', '1'), ('U901', r'^SIG\+'), ('U901', r'^SIG-')),
    ('a9 LO -> MC1496 CAR+', ('J902', '1'), ('U901', r'^CAR\+'), ('U901', r'^CAR-')),
    ('a9 IF <- MC1496 OUT+', ('J903', '1'), ('U901', r'^OUT\+'), ('U901', r'^OUT-')),
    # a12 PAM8302A: the analog input pair and the bridge output pair to the speaker terminal
    ('a12 SPEAKER IN -> PAM8302A IN+', ('J1201', '1'), ('U1201', r'^IN\+'), ('U1201', r'^IN-')),
    ('a12 SPK pin 1 <- PAM8302A VO+', ('J1203', '1'), ('U1201', r'^VO\+'), ('U1201', r'^VO-')),
    ('a12 SPK pin 2 <- PAM8302A VO-', ('J1203', '2'), ('U1201', r'^VO-'), ('U1201', r'^VO\+')),
    # a11 DRV8837 bridge to the TX socket (pins 1 and 5)
    ('a11 TX pin 1 <- DRV8837 OUT1', ('J1102', '1'), ('U1101', r'^OUT1'), ('U1101', r'^OUT2')),
    ('a11 TX pin 5 <- DRV8837 OUT2', ('J1102', '5'), ('U1101', r'^OUT2'), ('U1101', r'^OUT1')),
]
