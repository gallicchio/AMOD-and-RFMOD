"""Pin audit config: AMOD-and-RFMOD, PhMOD (physics module), rev A, not yet ordered (README line 12).
Data sheet sources: see _common.py (txt files in the 2026-11-16 scratch area, pdftotext -layout)."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'phmod.net')   # identical to a fresh kicad-cli export, 2026-11-16


RAILS = dict(RAILS_BASE)
RAILS.update({
    # h1: TPS65130 U101.  +14V = VFBP x (1 + R105/R104) = 1.213 V x (1 + 1 M / 95.3 k) = 13.94 V; with VFBP 1.189-1.237 V
    # (TPS65130RGER_C54989.txt:275) and 1 % resistors: 13.42-14.53 V.
    '+14V': (13.42, 14.53),
    # -14V = VFBN - (VREF - VFBN) x R102/R101 = -1.213 V x 1 M / 86.6 k = -14.01 V; with VREF 1.2-1.225 V (:272), VFBN
    # -0.024..+0.024 V (:276) and 1 % resistors: -14.79..-13.28 V.
    '-14V': (-14.79, -13.28),
    # VIN behind R103 100 ohm from +5V: less the 500 uA maximum VIN current (:306-307) x 100 ohm = 0.05 V
    '/h1_VINF': (4.60, 5.25),
    # the TPS65130's own reference output, :280 "VREF Reference voltage IREF = 10 uA 1.2 1.213 1.225 V"
    '/h1_VREF': (1.2, 1.225),
    # tile rails behind each tile's AO3401A from +5V
    '/h3_VS': switched(RAIL_5V), '/h4_VS': switched(RAIL_5V), '/h5_VS': switched(RAIL_5V), '/h6_VS': switched(RAIL_5V),
    '/h7_VS': switched(RAIL_5V), '/h8_VS': switched(RAIL_5V), '/h9_VS': switched(RAIL_5V), '/h10_VS': switched(RAIL_5V),
    # h9's TPS22917 output: h9_VS through the switch's tens of milliohms at a few mA
    '/h9_VN': switched(switched(RAIL_5V)),
    # h4's coil supply VM: h4_VS through the ideal diode U403 + Q402 (LM74700, AO3404A), or 6-18 V outside through an SS34.
    # Low end, USB alone: 4.53 V at the 1.3 A limit from 4.75 V at the USB-C (boards/phmod.py).  High end 18.0 V.
    # NOT in range to START: the lockout may release as late as 4.6 V (DRV8876PWPR_C575551.txt:386-389; REVB.md 1.6).
    '/h4_VM': (4.53, 18.0),
    # h4 DRV8876 VREF: R403 5.1k from h4_VS, R404 3.3k to GND: x 0.3929 (1 %: 0.3881..0.3977) of 4.64..5.25 V
    '/h4_VREF': (round(0.3881 * 4.64, 3), round(0.3977 * 5.25, 3)),
})

PARTS = dict(COMMON_PARTS)
PARTS.update({
    'THS3095': {  # THS3095DDAR, SO-8 PowerPAD, +-14 V
        '1': ('REF', -13.28, 13.42 - 4, 'THS3095DDAR_C1849412.txt:243 "REF 1 I Voltage reference input to set PD threshold level"; :429 "REF voltage range VS- to VS+ - 4 V" (on GND)'),
        '4': ('VS-', -16, -5, 'THS3095DDAR_C1849412.txt:247 "VS- 4 P Negative power supply"; :297 "Dual supply +-5 +-15 +-16"'),
        '7': ('VS+', 5, 16, 'THS3095DDAR_C1849412.txt:248 "VS+ 7 P Positive power supply"; :297 "Dual supply +-5 +-15 +-16"'),
        '9': ('PAD', 0, 0, 'THS3095DDAR_C1849412.txt:1695 "Connect all holes to the internal ground plane. The PowerPAD is electrically isolated from the silicon"'),
    },
    'LMH6629': {  # LMH6629MFX/NOPB, SOT-23-5 (DBV); V- on GND on every PhMOD instance
        '2': ('V-', 0, 0, 'LMH6629MFX_NOPB_C2059678.txt:183 "V- 2 5 I Negative supply" (on GND)'),
        '5': ('V+', 2.7, 5.5, 'LMH6629MFX_NOPB_C2059678.txt:185 "V 5 8 I Positive supply"; :234 "Supply Voltage (V+ - V-) 2.7 5.5 V"'),
    },
    'TPS65130': {  # TPS65130RGER, VQFN-24 (RGE)
        '2': ('PGND', 0, 0, 'TPS65130RGER_C54989.txt:172 "PGND 2, 3 - Power ground pin"'),
        '3': ('PGND', 0, 0, 'TPS65130RGER_C54989.txt:172 "PGND 2, 3 - Power ground pin"'),
        '19': ('AGND', 0, 0, 'TPS65130RGER_C54989.txt:161 "AGND 19 - Analog ground pin"'),
        '25': ('EP', 0, 0, 'TPS65130RGER_C54989.txt:141 "24-PIN VQFN With PowerPAD" (the pad on GND)'),
        '4': ('VIN', 2.7, 5.5, 'TPS65130RGER_C54989.txt:176 "VIN 4 I Control supply input"; :226 "VIN and INN pins 2.7 5.5 V"'),
        '5': ('INN', 2.7, 5.5, 'TPS65130RGER_C54989.txt:169 "INN 5, 6 I Inverting converter switch input"; :226 "input voltage range at VIN and INN pins 2.7 5.5 V"'),
        '6': ('INN', 2.7, 5.5, 'TPS65130RGER_C54989.txt:169 "INN 5, 6"; :226 "2.7 5.5 V"'),
        '8': ('ENP', 1.4, 5.5, 'TPS65130RGER_C54989.txt:166 "ENP 8 I ... (0 V: disabled, VIN: enabled)"; :231 "VENN, VENP Enable signals voltage 0 5.5 V"; :290 "VIH 1.4 V" (tied high)'),
        '10': ('ENN', 1.4, 5.5, 'TPS65130RGER_C54989.txt:165 "ENN 10 I ... (0 V: disabled, VIN: enabled)"; :231 "0 5.5 V"; :290 "VIH 1.4 V" (tied high)'),
        '9': ('PSP', 0, 0.4, 'TPS65130RGER_C54989.txt:175 "PSP 9 I Power-save mode enable ... (0 V: disabled, VIN: enabled)"; :293 "VIL 0.4 V" (tied low: power save off)'),
        '11': ('PSN', 0, 0.4, 'TPS65130RGER_C54989.txt:174 "PSN 11 I"; :293 "VIL 0.4 V" (tied low: power save off)'),
        '12': ('NC', None, None, 'TPS65130RGER_C54989.txt:171 "NC 12, 20 - Not connected"'),
        '20': ('NC', None, None, 'TPS65130RGER_C54989.txt:171 "NC 12, 20 - Not connected"'),
        '17': ('VREF', 1.2, 1.225, 'TPS65130RGER_C54989.txt:180 "VREF 17 O Reference output voltage"; :272 "VREF Reference voltage 1.2 1.213 1.225 V"'),
        '23': ('VPOS', 5.25 + 0.5, 15.0, 'TPS65130RGER_C54989.txt:178 "VPOS 23 I Positive output voltage sense input"; :228 "VPOS Adjustable output voltage range for the boost converter VI + 0.5 15 V" (VI up to 5.25 V)'),
        '15': ('VNEG', -15.0, -2.0, 'TPS65130RGER_C54989.txt:177 "VNEG 15 I Negative output voltage sense input"; :229 "VNEG Adjustable output voltage range for the inverting converter -15 -2 V"'),
    },
    'DRV8876': {  # DRV8876PWPR, HTSSOP-16 (PWP)
        '11': ('VM', 4.5, 37, 'DRV8876PWPR_C575551.txt:209 "VM 9 11 PWR 4.5-V to 37-V power supply input"; :268 "VVM Power supply voltage VM 4.5 37 V"'),
        '15': ('GND', 0, 0, 'DRV8876PWPR_C575551.txt:189 "GND 13 15 PWR Device ground."'),
        '9': ('PGND', 0, 0, 'DRV8876PWPR_C575551.txt:202 "PGND 7 9 PWR Device power ground."'),
        '17': ('PAD', 0, 0, 'DRV8876PWPR_C575551.txt:214 "PAD - - - Thermal pad. Connect to system ground."'),
        '5': ('VREF', 0, 3.6, 'DRV8876PWPR_C575551.txt:212 "VREF 3 5 I"; :275 "VVREF Current limit reference voltage VREF 0 3.6 V"'),
        '3': ('nSLEEP', 1.5, 5.5, 'DRV8876PWPR_C575551.txt:198 "nSLEEP 1 3 I ... Logic high to enable device"; :321 "VIH Input logic high voltage 1.5 5.5 V" (tied to the tile rail)'),
        '7': ('IMODE', 0, 0, 'DRV8876PWPR_C575551.txt:191 "IMODE 5 7 I ... Quad-level input"; :874 "Quad-Level 1 RIMODE = GND Fixed Off-Time Automatic Retry" (on GND)'),
        '16': ('PMODE', 0, 0.65, 'DRV8876PWPR_C575551.txt:204 "PMODE 14 16 I ... Tri-level input"; :329 "VTIL Tri-level input logic low voltage 0 0.65 V"; :696 "PMODE = Logic Low PH/EN" (on GND)'),
    },
})

SERIES_C = {'C501', 'C505', 'C601', 'C905'}     # h5's, h6's and h9's input coupling capacitors
PAIRS = [
    # h7 reflection bridge: the DUT jack J703 on arm A into U702's +IN (REFL = 2 VA - 2 VB), the reference arm B
    # into U701 (INC = 2 VB).  REFL/INC = (ZL - 50)/(ZL + 50), traced in PIN_AUDIT.md.
    ('h7 DUT jack -> U702 +IN (arm A)', ('J703', '1'), ('U702', r'^\+IN'), ('U702', r'^-IN')),
    # h2 THS3095, non-inverting x (1 + 866/95.3) = 10.1
    ('h2 IN jack -> THS3095 +', ('J201', '1'), ('U201', r'^\+_3'), ('U201', r'^-_2')),
    # h3 OPA847, non-inverting x (1 + 1.1k/100) = 12; J303 is the line from the duplexer
    ('h3 LINE jack -> OPA847 +IN', ('J303', '1'), ('U301', r'^\+IN'), ('U301', r'^-IN')),
    # h5 two LMH6629, non-inverting x (1 + 240/27) = 9.9
    ('h5 IN A -> U501 +IN', ('J501', '1'), ('U501', r'^\+IN'), ('U501', r'^-IN')),
    ('h5 IN B -> U502 +IN', ('J503', '1'), ('U502', r'^\+IN'), ('U502', r'^-IN')),
    # h6 OPA810 x101
    ('h6 IN -> U601 +IN', ('J601', '1'), ('U601', r'^\+IN'), ('U601', r'^-IN')),
    # h10 SET jack -> the current loop's + input (I = SET / 10 ohm)
    ('h10 SET jack -> U1001 +IN', ('J1001', '1'), ('U1001', r'^\+IN'), ('U1001', r'^-IN')),
    # h4 coil terminal J403: pin 2 OUT1, pin 1 OUT2
    ('h4 coil pin 2 <- DRV8876 OUT1', ('J403', '2'), ('U401', r'^OUT1'), ('U401', r'^OUT2')),
    ('h4 coil pin 1 <- DRV8876 OUT2', ('J403', '1'), ('U401', r'^OUT2'), ('U401', r'^OUT1')),
]
