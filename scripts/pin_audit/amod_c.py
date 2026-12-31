"""Pin audit config: AMOD-C (conversion), ~/pcbs/AMOD-and-RFMOD, rev A (not yet ordered: README.md line 12).

    python3 ~/OpticsPCBs/tools/pin_audit/pin_audit.py AMOD-and-RFMOD_amod_c.py -v > AMOD-and-RFMOD_amod_c.out

Netlist: out/amod_c.net (2026-10-29 21:33:49, 4 s newer than hardware/amod_c.kicad_sch; identical in parts, nets and
pin functions to a fresh `kicad-cli sch export netlist` of the schematic, 2026-11-16).

Sources: see _common.py.  In addition, 'amod_c/fetched_<part>.txt' is pdftotext -layout of
https://www.ti.com/lit/ds/symlink/<part>.pdf fetched 2026-11-16 into the scratch area (opa2810: the on-disk
OPA2810IDR_C1849413.pdf is a 2017 Chinese advance-information sheet without the D (SOIC) package; tlv3201-q1: the
ordered part is TLV3201AQDCKRQ1 and the on-disk sheet is the commercial TLV3201; sn74lvc1g3157, tmux4053: current
revisions, same pinout and limits as the on-disk sheets).
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_c.net')

V5S = switched(RAIL_5V)        # (4.64, 5.25): a tile's 5 V behind its AO3401A
V3S = switched(RAIL_3V3)       # (3.22, 3.37): c8's 3.3 V behind its AO3401A (Q801 source on +3V3)

RAILS = dict(RAILS_BASE)
RAILS.update({
    # tile rails: each /cN_VS is Q<N>01's drain (AO3401A), source on +5V (Q201..Q701, Q901..Q1201) or +3V3 (Q801)
    '/c2_VS': V5S, '/c3_VS': V5S, '/c4_VS': V5S, '/c5_VS': V5S, '/c6_VS': V5S, '/c7_VS': V5S,
    '/c9_VS': V5S, '/c10_VS': V5S, '/c11_VS': V5S, '/c12_VS': V5S,
    '/c8_VS': V3S,
    '/c6_V3': V3S,                     # c6's 3.3 V behind its second P-FET, Q602 (source on +3V3)
    # c2 buck (U201 TLV62568): FB node = R203 100k from VB, R202 20k to GND, R201 100k to the TRIM jack.
    #   VB = VFB (1 + 100k/20k + 100k/100k) - TRIM = 7 VFB - TRIM; VFB 0.588-0.612 V (TLV62568DBVR_C163219.txt:290).
    #   TRIM open: VB = 6 VFB = 3.53-3.67 V; TRIM 0 V: 4.12-4.28 V; TRIM +2 V (the silk's limit): 2.12-2.28 V;
    #   TRIM below about -0.8 V asks for more than VIN and the buck runs at 100 % duty: VB <= c2_VS <= 5.25 V.
    '/c2_VB': (2.12, 5.25),
    '/c2_FB': (0.588, 0.612),          # regulated (TLV62568DBVR_C163219.txt:290 "VFB Feedback regulation voltage 0.588 0.6 0.612 V")
    '/c2_SW': (0.0, 5.25),             # the switch node swings between GND and VIN (c2_VS)
    # c2 LDO (U202 TPS7A2033) output: 3.3 V +-1.5 % + 19 mV when VB >= 3.3 V + 145 mV dropout; the tile drives it
    #   into dropout on purpose (TRIM above about +0.7 V), when VL follows VB less the dropout.  Regulating range here.
    '/c2_VL': RAIL_3V3,
    # c3 charge pump (U302 ICL7660A, clocked by the host): VOUT = -V+ x 1k/(1k + ROUT) into R303's 1 k (+ 57 k of
    #   divider): ROUT 60 typ, 120 max (ICL7660AIBAZA-T_C7881.txt "Output Source Resistance ROUT IOUT = 20mA 60 100,
    #   -25..85 C 120"); V+ = c3_VS 4.64-5.25 V: -5.25 (ROUT -> 0) .. -4.64 x 1000/1120 = -4.14 V.  0 V when unclocked.
    '/c3_VO': (-5.25, -4.14),
})

D_ = 'TLV62568DBVR_C163219.txt'
PARTS = dict(COMMON_PARTS)
PARTS.update({
    'TLV62568': {  # TLV62568DBVR, SOT-23-5
        '1': ('EN', 1.2, 5.5, D_ + ':178 "EN 1 1 5 I" (SOT23-5 pin 1), :179 "Do not leave floating"; :278 "VIH High-level threshold at EN pin 0.95 1.2 V"; tied to VIN: must exceed 1.2 V, within VIN max 5.5'),
        '2': ('GND', 0, 0, D_ + ':180 "GND 2 2 2 PWR Ground pin."'),
        '3': ('SW', 0, 5.5, D_ + ':182 "SW 3 3 4 PWR"; :209 abs max "SW (DC) -0.3 VIN+0.3 V": the node swings 0..VIN (VIN max 5.5, :233)'),
        '4': ('VIN', 2.5, 5.5, D_ + ':184 "VIN 4 4 3 PWR Power supply voltage input."; :233 "VIN Input voltage 2.5 5.5 V"'),
        '5': ('FB', 0.588, 0.612, D_ + ':189 "FB 5 6 1 I"; :290 "VFB Feedback regulation voltage 0.588 0.6 0.612 V"'),
    },
    'ICL7660A': {  # ICL7660AIBAZA-T, SOIC-8
        '1': ('NC', None, None, 'ICL7660AIBAZA-T_C7881.txt:58 ICL7660A "NC 1 8 V+"'),
        '3': ('GND', 0, 0, 'ICL7660AIBAZA-T_C7881.txt:62 ICL7660A "GND 3 6 LV"'),
        '5': ('VOUT', -12.0, -1.5, 'ICL7660AIBAZA-T_C7881.txt:64 ICL7660A "CAP- 4 5 VOUT"; :24-25 "1.5V to 12V, resulting in complementary output voltages of -1.5V to -12V" (VOUT = -V+ less ROUT x IOUT; the rail is derived in RAILS)'),
        '6': ('NC', None, None, 'ICL7660AIBAZA-T_C7881.txt:62 "6 LV"; :594-596 "For supply voltages greater than 3.5V, the LV terminal must be left open to ensure latchup-proof operation" (name NC = must be unconnected)'),
        '8': ('V+', 3.0, 12.0, 'ICL7660AIBAZA-T_C7881.txt:58 "NC 1 8 V+"; :154 "Supply Voltage Range - High V+H RL = 10k, LV Open 3.0 12 V"'),
    },
    'LV1T34': {  # SN74LV1T34DCKR, SC70-5 (same pinout as DBV)
        '1': ('NC', None, None, 'SN74LV1T34DBVR_C100024.txt:47 "N.C. 1 5 VCC" (DCK or DBV PACKAGE, :43)'),
        '3': ('GND', 0, 0, 'SN74LV1T34DBVR_C100024.txt:55 "GND 3 4 Y"'),
        '5': ('VCC', 1.6, 5.5, 'SN74LV1T34DBVR_C100024.txt:47 "N.C. 1 5 VCC"; :338 "VCC Supply voltage 1.6 5.5 V"'),
    },
    'MAX7410': {  # MAX7410EUA+T, uMAX-8
        '3': ('GND', 0, 0, 'MAX7410EUA_T_C17492626.txt:511 "3 GND Ground"'),
        '4': ('VDD', 4.5, 5.5, 'MAX7410EUA_T_C17492626.txt:512 "4 VDD Positive Supply Input: +5V for MAX7409/MAX7410"; :149 "Supply Voltage VDD 4.5 5.5 V"'),
        '7': ('SHDN', 4.5, 5.5, 'MAX7410EUA_T_C17492626.txt:518 "7 SHDN ... drive high or connect to VDD for normal operation"; :154 "SHDN Input High VSDH 4.5 V" (tied to VDD)'),
    },
    'OPA2810': {  # OPA2810IDR, SOIC-8, V+ on c6_VS (4.64..5.25), V- on -5V (-5.25..-4.35)
        '4': ('VS-', 5.25 - 27, 4.64 - 4.75, 'amod_c/fetched_opa2810.txt:198 "VS- 4 P Negative power supply pin" (D, DCN, DGK, :171); :250 "VS Total supply voltage 4.75 27 V": with VS+ 4.64..5.25, VS- within (5.25-27)..(4.64-4.75)'),
        '8': ('VS+', 4.75 - 4.35, 27 - 5.25, 'amod_c/fetched_opa2810.txt:202 "VS+ 8 P Positive power supply pin"; :250 "VS Total supply voltage 4.75 27 V": with VS- -5.25..-4.35, VS+ within (4.75-4.35)..(27-5.25)'),
    },
    '74LVC1G79': {  # SN74LVC1G79DBVR, SOT-23-5
        '3': ('GND', 0, 0, 'fetched_sn74lvc1g79.txt:149 "GND 3 C1 - Ground"'),
        '5': ('VCC', 1.65, 5.5, 'fetched_sn74lvc1g79.txt:151 "VCC 5 A2 - Positive Supply"; :209-210 "VCC Supply voltage Operating 1.65 5.5 V"'),
    },
    '74LVC1G3157': {  # SN74LVC1G3157DBVR, SOT-23-6
        '2': ('GND', 0, 0, 'SN74LVC1G3157DBVR_C10426.txt:12 "GND 2 5 VCC"'),
        '5': ('VCC', 1.65, 5.5, 'SN74LVC1G3157DBVR_C10426.txt:12 "GND 2 5 VCC"; :135 "VCC 1.65 5.5 V" (recommended operating conditions, :133)'),
    },
    'TLV3201': {  # TLV3201AQDCKRQ1, SC70-5 (DCK)
        '2': ('GND', 0, 0, 'amod_c/fetched_tlv3201-q1.txt:166 "GND 2 - Negative supply, ground"; TLV3201AIDBVR_C105188.txt:324 (DCK, DBV) "GND 2"'),
        '5': ('VCC', 2.7, 5.5, 'amod_c/fetched_tlv3201-q1.txt:170 "VCC 5 - Positive supply"; :247 "VS Supply voltage 2.7 5.5 V"'),
    },
    'TLC555': {  # TLC555CDR, SOIC-8
        '1': ('GND', 0, 0, 'fetched_tlc555.txt:133 "GND 1 - Ground."'),
        '4': ('RESET', 1.8, 15, 'fetched_tlc555.txt:136 "RESET 4 Input Active low reset input"; :416-418 "VI(RESET) Reset voltage ... 0.3 1.8 V" (VDD 5 V table; tied to VDD: must exceed 1.8 V)'),
        '8': ('VDD', 2, 15, 'fetched_tlc555.txt:139 "VDD 8 - Power-supply voltage."; :231-233 "TLC555C 2 15 ... VDD Supply voltage"'),
    },
    'OPA2197': {  # OPA2197IDGKR, VSSOP-8, V+ on c12_VS (4.64..5.25), V- on -5V (-5.25..-4.35)
        '4': ('V-', 5.25 - 36, 4.64 - 4.5, 'fetched_opa2197.txt:239 "V- 4 11 - Negative (lowest) power supply" (OPA2197 D, DGK, :224-225); :289-291 "Supply voltage, VS = (V+) - (V-) ... Single supply 4.5 36": V- within (5.25-36)..(4.64-4.5)'),
        '8': ('V+', 4.5 - 4.35, 36 - 5.25, 'fetched_opa2197.txt:238 "V+ 8 4 - Positive (highest) power supply"; :289-291 VS 4.5..36 V: V+ within (4.5-4.35)..(36-5.25)'),
    },
})

# Pass-through pins for the walks: the buffers' A -> Y; the CD74HC4053's throws in the signal path, A1 <-> A and B1 <-> B
# (the 0 throws of c5 go to ground): CD74HC4053_ti.txt, the 4053's pin table.
PASSTHRU = {
    'LV1T34': {'2': '4'},
    'CD74HC4053': {'13': '14', '14': '13', '15': '1', '1': '15'},
}
SERIES_C = {'C501'}             # c5's switched 1 nF between D1 and D2

# Lines from the Pmod plug (Digilent's numbering: plug pin k is pad 2k, pin k + 6 is pad 2k - 1; scripts/check_pmod.py checks
# it from the pads' places), and the analog pairs.
PAIRS = [
    ('Pmod pin 1 IO1 -> c6 CLK', ('J904', '2'), ('U603', r'^C'), ('U801', r'.')),
    ('Pmod pin 2 IO2 <- c8 BIT', ('J904', '4'), ('U801', r'^OUT'), ('U603', r'.')),
    ('Pmod pin 3 IO3 -> c4 CLK', ('J904', '6'), ('U401', r'^CLK'), ('U302', r'.')),
    ('Pmod pin 4 IO4 -> c5 phi1', ('J904', '8'), ('U501', r'^S0'), ('U501', r'^S1')),
    ('Pmod pin 7 IO5 -> c7 switch', ('J904', '1'), ('U701', r'^S0'), ('U701', r'^S1')),
    ('Pmod pin 8 IO6 -> c3 OSC', ('J904', '3'), ('U302', r'^OSC'), ('U401', r'.')),
    ('Pmod pin 9 IO7 <- c6 bit Q', ('J904', '5'), ('U603', r'^Q'), ('U603', r'^D')),
    ('Pmod pin 10 IO8 -> c5 phi2', ('J904', '7'), ('U501', r'^S1'), ('U501', r'^S0')),
    # c9 differential pair: IN+ on B1, IN- on B2; C1 (IN+ side) on the mirror's diode side, C2 on the TIA's node
    ('c9 IN+ -> pair B1', ('J901', '1'), ('Q903', r'^B1'), ('Q903', r'^B2')),
    ('c9 IN- -> pair B2', ('J902', '1'), ('Q903', r'^B2'), ('Q903', r'^B1')),
    ('c9 C1 -> mirror diode (C1)', ('Q903', '3'), ('Q902', r'^C1'), ('U901', r'.')),
    ('c9 C2 -> TIA -IN', ('Q903', '6'), ('U901', r'^-IN'), ('U901', r'^\+IN')),
    # c8 comparator: IN on IN+, DAC on IN- (BIT high = IN above DAC)
    ('c8 IN -> TLV3201 IN+', ('J801', '1'), ('U801', r'^IN\+'), ('U801', r'^IN-')),
    ('c8 DAC -> TLV3201 IN-', ('J802', '1'), ('U801', r'^IN-'), ('U801', r'^IN\+')),
    # c6 delta-sigma: second integrator into the comparator's +, VMID on its -; the DACs into the right summing nodes
    ('c6 INT2 -> TLV3501 +', ('U601', '7'), ('U602', r'^\+'), ('U602', r'^-')),
    ('c6 VMID -> TLV3501 -', ('R609', '2'), ('U602', r'^-'), ('U602', r'^\+')),
    ('c6 DAC1 (U605) -> int1 -IN', ('U605', '4'), ('U601', r'^-_2$'), ('U601', r'^-_6$')),
    ('c6 DAC2 (U604) -> int2 -IN', ('U604', '4'), ('U601', r'^-_6$'), ('U601', r'^-_2$')),
    # c5: IN through S1B-D1, the 1 nF, D2-S2B to the integrator's inverting input
    ('c5 IN -> SC -> OPA810 -IN', ('J501', '1'), ('U502', r'^-IN'), ('U502', r'^\+IN')),
    # c7: IN through the switch, onto the hold capacitor and into the follower's + input
    ('c7 IN -> switch -> OPA810 +IN', ('J701', '1'), ('U702', r'^\+IN'), ('U702', r'^-IN')),
    # c12: IN into both inverting inputs (stage 1 through 10 k, stage 2 through 20 k)
    ('c12 IN -> OPA2197 -IN A', ('J1201', '1'), ('U1201', r'^-_2$'), ('U1201', r'^\+')),
]
