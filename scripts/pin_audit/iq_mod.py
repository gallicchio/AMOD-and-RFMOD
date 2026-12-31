"""Pin audit: ~/pcbs/AMOD-and-RFMOD IQ-MOD (iq_mod), rev A, not yet ordered (README line 12).

    python3 ~/OpticsPCBs/tools/pin_audit/pin_audit.py AMOD-and-RFMOD_iq_mod.py -v > AMOD-and-RFMOD_iq_mod.out

Netlist: out/iq_mod.net (2026-10-29 21:41:24, 4 s newer than hardware/iq_mod.kicad_sch; parts, nets and pin functions
identical to a fresh `kicad-cli sch export netlist` of the schematic, 2026-11-16).  Data sheet sources: see the common
file's docstring ('<name>.txt:<line>' = pdftotext -layout of ~/pcbs/AMOD-and-RFMOD/datasheets/<name>.pdf).
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'iq_mod.net')

# ---- rails ------------------------------------------------------------------------------------------------------------
# Every tile's VS is an AO3401A (Q101..Q801, S on +5V, D on /qN_VS, G grounded by the tile's slide switch) from +5V
# (4.65-5.25 V, the common file).  Drop = I x RDS(on) < 60 mohm at VGS = -4.5 V (fetched_ao3401a.txt:12 "RDS(ON) (at
# VGS =-4.5V) < 60mW"), I from each tile's data sheet:
#   q1  ADL5375 194 mA (ADL5375-05ACPZ-R7_C579150.txt:296, DSOP low)           -> 12 mV
#   q2  ADL5380 245 mA (ADL5380ACPZ-R7_C579152.txt:140) + 2 x OPA810            -> 15 mV
#   q3  MAX2871 165 mA typ, both channels max power (MAX2871.txt:108) via the LDO -> 10 mV
#   q4  QPL9547 100 mA max (QPL9547TR7_C5367093.txt:82-83)                      ->  6 mV
#   q6  AD8318 82 mA max (AD8318ACPZ-REEL7_C578694.txt:276)                     ->  5 mV
#   q7  ADL5611 124 mA max (ADL5611ARKZ-R7_C208262.txt:202) + 3 mA noise diode ->  8 mV
#   q8  MAX2659 5.6 mA + an active antenna (10-30 mA, HANDBOOK_iq_mod.md:238)   ->  2 mV
# /q7_VN: TPS22917 U701 from /q7_VS, RON 120 mohm max at VIN = 5 V, -40..85 C (TPS22917DBVR_C2681320.txt:252-254)
#   x 127 mA = 15 mV more.  /q7_AOUT (ADL5611 RFOUT = its supply) sits behind L701 (43 nH) and is inherited by the
#   engine; L701's DC resistance is not known (no data sheet for it) and is not subtracted.
# /q3_V33, /q8_V33: TPS7A2033PDBVR (U301, U802; fixed 3.3 V): 3.3 V +-1.5 % = 3.2505-3.3495 V.  TPS7A20.txt:275-280
#   states that tolerance "IOUT = 1 mA to 300 mA" and VIN = VOUT(NOM) + 0.3 V to 6.0 V, so it already holds the load and
#   line regulation.  (The common file's RAIL_3V3, 3.23-3.37 V, and its '3.3V' OUT range, 3.2505-3.3685 V, disagree with
#   each other and with this; this config overrides both for its own two LDOs, below.)  Their inputs /q3_VS, /q8_VS
#   (>= 4.64 V) are 1.34 V above the output, far above the 145 mV dropout (TPS7A20.txt:309-319, DBV, 300 mA).
#   q3's load: the MAX2871, 165 mA typ / 200 mA max with both outputs at full power (MAX2871.txt:109): inside 300 mA;
#   (5.25 - 3.3) V x 0.2 A = 0.39 W at 187 C/W (TPS7A20.txt, DBV RthJA) = +73 C: warm, inside its 125 C junction.
# /q6_VO is not a rail: the AD8318's VOUT, which VSET follows in measurement mode, 0.5 V at 0 dBm to 2.1 V at -65 dBm
#   (AD8318ACPZ-REEL7_C578694.txt:262-264); listed so that VSET (named like a supply) can be checked.
RAILS = dict(RAILS_BASE)
RAILS.update({
    '/q1_VS': (4.638, 5.25),
    '/q2_VS': (4.635, 5.25),
    '/q3_VS': (4.640, 5.25),
    '/q4_VS': switched(RAIL_5V),
    '/q6_VS': switched(RAIL_5V),
    '/q7_VS': switched(RAIL_5V),
    '/q7_VN': (4.625, 5.25),
    '/q8_VS': switched(RAIL_5V),
    '/q3_V33': (3.2505, 3.3495),
    '/q8_V33': (3.2505, 3.3495),
    '/q6_VO': (0.5, 2.1),
})

# ---- the parts only IQ-MOD has ------------------------------------------------------------------------------------------
_A75 = 'ADL5375-05ACPZ-R7_C579150.txt'
_A80 = 'ADL5380ACPZ-R7_C579152.txt'
_A18 = 'AD8318ACPZ-REEL7_C578694.txt'
_gnd = lambda src: ('GND', 0, 0, src)

PARTS = dict(COMMON_PARTS)
PARTS.update({
    'ADL5375': dict(
        [(p, _gnd(_A75 + ':374-375 "2, 5, 8, 11, 12, 14, 17, 19, 20, 23 COMM Input Common Pins. Connect to the ground plane"'))
         for p in ('2', '5', '8', '11', '12', '14', '17', '19', '20', '23')] +
        [('25', _gnd(_A75 + ':392 "EP Exposed Paddle. Connect to the ground plane via a low impedance path."'))] +
        [(p, ('NC', None, None, _A75 + ':381 "6, 7, 13, 15, NC No Connect. These pins can be left open or tied to ground."'))
         for p in ('6', '7', '13', '15')] +
        [('1', ('DSOP', 0, 0.8, _A75 + ':372 "1 DSOP Output Disable. A logic high on this pin disables the RF output. Connect this pin to ground"; :293 "DSOP Low Level (Logic 0) 0.8 V"')),
         ('18', ('VPS1', 4.75, 5.25, _A75 + ':390 "18, 24 VPS1, VPS2 Positive Supply Voltage Pins"; :295 "Voltage 4.75 5.25 V"')),
         ('24', ('VPS2', 4.75, 5.25, _A75 + ':390 "18, 24 VPS1, VPS2 Positive Supply Voltage Pins"; :295 "Voltage 4.75 5.25 V"'))]),
    'ADL5380': dict(
        [(p, _gnd(_A80 + ':282-283 "1, 2, 5, 8, 11, 14, 17, 18, 20, 23 GND1, GND2, GND3, GND4 Ground Connect."'))
         for p in ('1', '2', '5', '8', '11', '14', '17', '18', '20', '23')] +
        [('25', _gnd(_A80 + ':305 "EP Exposed Pad. The exposed pad should be connected to a low impedance thermal and electrical ground plane"'))] +
        [(p, ('VCC', 4.75, 5.25, _A80 + ':287 "6, 13, 24 VCC1, VCC2, VCC3 Supply."; :139 "Voltage 4.75 5.25 V"')) for p in ('6', '13', '24')] +
        [('7', ('ENBL', 0, 1.7, _A80 + ':289 "7 ENBL Enable Control. When pulled low, the part is fully enabled"; :147 "ENBL Low Level (Logic 0) 1.7 V"')),
         ('12', ('NC', None, None, _A80 + ':296 "12 NC No Connect. Do not connect to this pin."'))]),
    'AD8318': dict(
        [(p, _gnd(_A18 + ':341 "1, 2, 11, 12 CMIP Device Common (Input System Ground)."')) for p in ('1', '2', '11', '12')] +
        [('17', _gnd(_A18 + ':353 "EPAD Internally Connected to CMIP (Solder to Ground)."')),
         ('8', _gnd(_A18 + ':346 "8 CMOP Device Common (Output System Ground)."')),
         ('3', ('VPSI', 4.5, 5.5, _A18 + ':342 "3, 4 VPSI Positive Supply Voltage (Input System): 4.5 V to 5.5 V"; :275 "Supply Voltage 4.5 5 5.5 V"')),
         ('4', ('VPSI', 4.5, 5.5, _A18 + ':342 "3, 4 VPSI Positive Supply Voltage (Input System): 4.5 V to 5.5 V"')),
         ('9', ('VPSO', 4.5, 5.5, _A18 + ':347 "9 VPSO Positive Supply Voltage (Output System): 4.5 V to 5.5 V"')),
         ('16', ('ENBL', 1.7, 5.5, _A18 + ':352 "16 ENBL Device Enable. Connect to VPSI for normal operation."; :271 "Logic Level to Enable Device 1.7 V"; :295 abs max "ENBL, VSET Voltage 0 to VPOS"')),
         ('7', ('VSET', 0, 4.5, _A18 + ':345 "7 VSET Setpoint Input for Controller Mode or Feedback Input for Measurement Mode."; :295 abs max "ENBL, VSET Voltage 0 to VPOS" (VPOS >= 4.5 V); not a supply: tied to VOUT'))]),
    'ADL5611': {   # SOT-89: its supply goes in on RFOUT through L701 (43 nH) from /q7_VN
        '2': _gnd('ADL5611ARKZ-R7_C208262.txt:345 "2 GND Ground. Connect this pin to a low impedance ground plane."'),
        '3': ('RFOUT/VPOS', 4.75, 5.25, 'ADL5611ARKZ-R7_C208262.txt:346 "3 RFOUT RF Output and Supply Voltage. DC bias is provided to this pin through an inductor"; :201 "Supply Voltage VPOS 4.75 5 5.25 V"'),
    },
    'MAX2659': {   # MAX2659ELT+, uDFN-6
        '1': _gnd('MAX2659ELT_T_C28043.txt:346 "1, 2 GND Ground. Connect to the PCB ground plane."'),
        '2': _gnd('MAX2659ELT_T_C28043.txt:346 "1, 2 GND Ground. Connect to the PCB ground plane."'),
        '4': ('VCC', 1.6, 3.6, 'MAX2659ELT_T_C28043.txt:348 "4 VCC Supply Voltage."; :106 "Supply Voltage 1.6 2.85 3.6 V"'),
        '5': ('SHDN', 1.1, 3.6, 'MAX2659ELT_T_C28043.txt:349 "5 SHDN Shutdown Input. A logic-low disables the device."; :110 "Digital Input-Logic High 1.1 V"; :87 abs max "Other Pins ... to (+ Operating VCC + 0.3V)"'),
    },
    'SKY13370': {  # SKY13370-374LF, DFN-6: no supply pin; V1 and V2 are host lines
        '5': _gnd('SKY13370-374LF_C105628.txt:59 "5 GND Ground"'),
        '7': _gnd('SKY13370-374LF_C105628.txt:302 "Exposed ground paddle should be grounded"'),
    },
    'HHM22137A1': {  # TDK directional coupler (passive)
        '2': _gnd('HHM22137A1_C415328.txt:95 "(2) GND"'),
        '5': _gnd('HHM22137A1_C415328.txt:95 "(5) GND"'),
    },
})
# The common '3.3V' table's OUT (pin 5) range adds 19 mV of load regulation above +1.5 %; TPS7A20.txt:275-280 already
# includes 1-300 mA in the +-1.5 %, so OUT is 3.2505-3.3495 V here.
PARTS['3.3V'] = dict(PARTS['3.3V'])
PARTS['3.3V']['5'] = ('OUT', 3.2505, 3.3495, 'TPS7A20.txt:172 "OUT 1 5 O"; :275-280 "Output voltage tolerance ... IOUT = 1 mA to 300 mA ... -1.5 1.5 % ... VOUT >= 2.8 V (DBV package)": 3.3 V +-1.5 % (the rail on OUT must be what a TPS7A2033 makes)')

# ---- pairs and signal lines, connector to chip ----------------------------------------------------------------------------
SERIES_C = {'C105', 'C106', 'C101', 'C201', 'C207', 'C309', 'C310', 'C311', 'C307', 'C401', 'C402', 'C601',
            'C704', 'C705', 'C801', 'C802', 'C1101', 'C1102', 'C1103'}
PAIRS = [
    # q1 ADL5375: I and Q enter single-ended on the P pins; the N pins sit on their bias divider
    ('q1 I IN jack -> IBBP', ('J101', '1'), ('U101', r'IBBP'), ('U101', r'IBBN')),
    ('q1 Q IN jack -> QBBP', ('J104', '1'), ('U101', r'QBBP'), ('U101', r'QBBN')),
    ('q1 LO IN jack -> LOIP', ('J102', '1'), ('U101', r'LOIP'), ('U101', r'LOIN')),
    ('q1 RF OUT jack <- RFOUT', ('J103', '1'), ('U101', r'RFOUT'), None),
    # q2 ADL5380: RF and LO single-ended; RF lands on RFIN (the - input: see PIN_AUDIT.md), LO on LOIP
    ('q2 RF IN jack -> RFIN', ('J203', '1'), ('U201', r'RFIN'), ('U201', r'RFIP')),
    ('q2 LO IN jack -> LOIP', ('J202', '1'), ('U201', r'LOIP'), ('U201', r'LOIN')),
    # q2 the demodulator's pairs into the OPA810 difference amplifiers: HI to +IN, LO to -IN
    ('q2 IHI -> U202 +IN', ('U201', '3'), ('U202', r'\+IN'), ('U202', r'-IN')),
    ('q2 ILO -> U202 -IN', ('U201', '4'), ('U202', r'-IN'), ('U202', r'\+IN')),
    ('q2 QHI -> U203 +IN', ('U201', '16'), ('U203', r'\+IN'), ('U203', r'-IN')),
    ('q2 QLO -> U203 -IN', ('U201', '15'), ('U203', r'-IN'), ('U203', r'\+IN')),
    ('q2 I OUT jack <- U202 OUT', ('J201', '1'), ('U202', r'OUT'), ('U203', r'.')),
    ('q2 Q OUT jack <- U203 OUT', ('J204', '1'), ('U203', r'OUT'), ('U202', r'.')),
    # q3 MAX2871: OUT A+ / OUT A- jacks to RFOUTA+ / RFOUTA-; REF IN
    ('q3 OUT A+ jack <- RFOUTA+', ('J301', '1'), ('U302', r'RFOUTA\+'), ('U302', r'RFOUTA-')),
    ('q3 OUT A- jack <- RFOUTA-', ('J303', '1'), ('U302', r'RFOUTA-'), ('U302', r'RFOUTA\+')),
    ('q3 REF IN jack -> REF_IN', ('J302', '1'), ('U302', r'REF_IN'), None),
    # q4 QPL9547
    ('q4 IN jack -> RF_IN', ('J401', '1'), ('U401', r'RF_IN'), ('U401', r'RF_OUT')),
    ('q4 OUT jack <- RF_OUT', ('J402', '1'), ('U401', r'RF_OUT'), ('U401', r'RF_IN')),
    # q5 couplers: IN -> U501 IN, FWD = U501 CPL, REFL = U502 CPL, OUT -> U502 IN
    ('q5 IN jack -> U501 IN', ('J501', '1'), ('U501', r'^IN'), ('U501', r'OUT|CPL|ISO')),
    ('q5 FWD jack <- U501 CPL', ('J502', '1'), ('U501', r'CPL'), ('U502', r'.')),
    ('q5 REFL jack <- U502 CPL', ('J503', '1'), ('U502', r'CPL'), ('U501', r'.')),
    ('q5 OUT jack -> U502 IN', ('J504', '1'), ('U502', r'^IN'), ('U502', r'OUT|CPL|ISO')),
    # q6 AD8318: INHI driven, INLO AC-grounded
    ('q6 IN jack -> INHI', ('J601', '1'), ('U601', r'INHI'), ('U601', r'INLO')),
    # q7 noise junction -> ADL5611 -> pad -> OUT
    ('q7 noise emitter -> ADL5611 IN', ('Q702', '2'), ('U702', r'^IN'), ('U702', r'OUT')),
    ('q7 OUT jack <- ADL5611 RFOUT', ('J701', '1'), ('U702', r'OUT'), ('U702', r'^IN')),
    # q8 GNSS: SAW -> 470 pF -> 6.8 nH -> RFIN; RFOUT -> SAW -> OUT
    ('q8 SAW1 out -> MAX2659 RFIN', ('FL801', '4'), ('U801', r'RFIN'), ('U801', r'RFOUT')),
    ('q8 MAX2659 RFOUT -> SAW2 in', ('U801', '6'), ('FL802', r'.'), ('U801', r'RFIN')),
    # q11 SKY13370: the jacks to the throws their silk names
    ('q11 RFC jack -> RFC', ('J1101', '1'), ('U1101', r'RFC'), ('U1101', r'RF1|RF2')),
    ('q11 RF1 jack -> RF1', ('J1103', '1'), ('U1101', r'RF1'), ('U1101', r'RFC|RF2')),
    ('q11 RF2 jack -> RF2', ('J1102', '1'), ('U1101', r'RF2'), ('U1101', r'RFC|RF1')),
]
