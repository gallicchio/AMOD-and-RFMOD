"""Pin audit config: ~/pcbs/AMOD-and-RFMOD, RF-MOD (rf_mod), rev A (not yet ordered, README line 12).

    python3 ~/OpticsPCBs/tools/pin_audit/pin_audit.py AMOD-and-RFMOD_rf_mod.py -v > AMOD-and-RFMOD_rf_mod.out

Netlist: the project's out/rf_mod.net (2026-10-29 21:38:02), 4 s newer than hardware/rf_mod.kicad_sch (21:37:58) and
identical (parts, nets, pin functions) to a fresh kicad-cli 10.0.7 export of that schematic made 2026-11-16.
Sources: see _common.py's docstring (ds_txt = pdftotext -layout of datasheets/*.pdf; fetched_* from the
manufacturer).  'MEMORY' rows are not checked against a data sheet.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'rf_mod.net')

# U1302 is a TLV75733PDRVR (WSON-6: 1 OUT, 6 IN) under the value '3.3V' that the TPS7A2033s (SOT-23-5: 1 IN, 5 OUT)
# also carry; the engine keys tables by value, so U1302 reads as 'TLV75733' here.  The netlist is not changed.
rename({'U1302': 'TLV75733'})

RAILS = dict(RAILS_BASE)
RAILS.update({
    # +8V: MT3608 U901 boost from +5V.  VOUT = VFB x (1 + R904 / R903) = 0.6 x (1 + 12k / 1k) = 7.8 V nominal
    #   (MT3608_C84817.txt:299-303 "VOUT = VREF (1 + R1/R2)"; :139 "FB Voltage 0.588 0.6 0.612 V"); R903 0402WGF1001TCE,
    #   R904 0402WGF1202TCE, both 1 %: ratio 11.88/1.01 = 11.76 .. 12.12/0.99 = 12.24 -> 0.588 x 12.76 = 7.50 V ..
    #   0.612 x 13.24 = 8.10 V.  The name '+8V' sits inside that band but the design value is 7.8 V (the handbook says
    #   7.8 V; the net, the LED's value and the silk say +8V).
    '+8V': (7.50, 8.10),
    # The tiles' switched rails: an AO3401A from +5V (r5, r7, r8, r10, r13) or from +8V (r12).
    '/r5_VS': switched(RAIL_5V), '/r7_VS': switched(RAIL_5V), '/r8_VS': switched(RAIL_5V),
    '/r10_VS': switched(RAIL_5V), '/r13_VS': switched(RAIL_5V),
    '/r12_VS': switched((7.50, 8.10)),
    # +3V3 (U902) and the tiles' 3.3 V (U701, U801, U1001): TPS7A2033PDBVR, fixed 3.3 V, +-1.5 % (TPS7A20.txt:279-280)
    #   = 3.2505-3.3495 V, and load regulation 19 mV over 1-300 mA (DBV) lowers it: 3.2315-3.3495 V.  Workaround: the
    #   common file's RAIL_3V3 (3.23-3.37, rounded outward) is wider than its own TPS7A2033 OUT range (3.2505-3.3685,
    #   load regulation added on the high side), so every TPS7A2033 OUT pin fails against it; this config uses the
    #   derived range for both the rails and the OUT pin (PARTS['3.3V'] below).
    '+3V3': (3.2315, 3.3495),
    '/r7_V33': (3.2315, 3.3495), '/r8_V33': (3.2315, 3.3495), '/r10_V33': (3.2315, 3.3495),
    # r13: TLV75733PDRVR U1302, fixed 3.3 V: +-1.5 % over TJ -40..125 C (fetched_tlv757p.txt:254 "VOUT >= 1V -1.5 1.5 %")
    #   = 3.2505-3.3495 V, less load regulation 0.044 V/A (DRV, :257) x 0.42 A (TRF3722 ICC 374 mA typ with LO out on,
    #   TRF3722IRGZR_C1850395.txt:313, about 420 mA at the top of its Figure 110-111 curves) = 18 mV: 3.232-3.3495 V.
    '/r13_V33': (3.232, 3.3495),
    # r12: the GALI-84+'s output pin (its supply) through L1201 27 nH from /r12_VD, which R1201 22 R (25121WJ0220T4E,
    #   5 %) feeds from /r12_VS.  Device: Vd 5.4-6.2 V at 100 mA (GALI-84__C3193261.txt:127), +3.3 mV/mA (:129).
    #   Solve I = (Vcc - Vd(I)) / R with Vd(I) = Vd100 + 0.0033 (I - 100 mA):
    #   low corner  Vcc 7.49, Vd100 6.2, R 23.1: I = 61 mA, node 6.07 V;  nominal 7.8 / 5.8 / 22: I = 92 mA, node 5.78 V;
    #   high corner Vcc 8.10, Vd100 5.4, R 20.9: I = 125 mA (abs max 160 mA, :137), node 5.49 V.
    '/r12_VD': (5.49, 6.07),
})

_TRF = 'TRF3722IRGZR_C1850395.txt'
_TRFV = '%s:279 "3.3 V power-supply voltage 3 3.3 3.6 V"' % _TRF
_TRFG = lambda: ('GND', 0, 0, '%s:215-217 "GND 5, 7, 11, 15, 17, 19, 20, 22, 26, 30, 37, 40, 43, 45 Ground"' % _TRF)
_TRFN = lambda: ('NC', None, None, '%s:222 "NC 9, 12, 13, 24, 25, 36 No connect"' % _TRF)

PARTS = dict(COMMON_PARTS)
PARTS['3.3V'] = dict(COMMON_PARTS['3.3V'])
PARTS['3.3V']['5'] = ('OUT', 3.2315, 3.3495, 'TPS7A20.txt:172 "OUT 1 5 O"; :279-280 "-1.5 1.5 % ... VOUT >= 2.8 V (DBV package)"; :294 load regulation "IOUT = 1 mA to 300 mA (DBV package) 19" mV, which lowers VOUT: 3.3 V x (1 +- 0.015) - 0..0.019 V')
PARTS.update({
    'TLV75733': {  # TLV75733PDRVR, WSON-6 (DRV) + pad
        '1': ('OUT', 3.2505 - 0.0185, 3.3495, 'fetched_tlv757p.txt:155 "OUT 5 5 1 O" (DRV pin 1); :254 "Output accuracy VOUT >= 1V -1.5 1.5 %"; :257 load regulation DRV 0.044 V/A x 0.42 A'),
        '2': ('NC', None, None, 'fetched_tlv757p.txt:153 "NC 4 4 2, 5 - No internal connection."'),
        '3': ('GND', 0, 0, 'fetched_tlv757p.txt:149 "GND 2 2 3 - Ground pin."'),
        '4': ('EN', 1.0, 5.5, 'fetched_tlv757p.txt:147 "EN 3 3 4 I"; :207 "VEN Enable voltage 0 5.5 V"; :327 "VHI 1 V" (tied high: above 1 V)'),
        '5': ('NC', None, None, 'fetched_tlv757p.txt:153 "NC 4 4 2, 5 - No internal connection."'),
        '6': ('IN', 1.45, 5.5, 'fetched_tlv757p.txt:151 "IN 1 1 6 I Input pin"; :205 "VIN Input voltage 1.45 5.5 V"'),
        '7': ('Thermal pad', 0, 0, 'fetched_tlv757p.txt:158-159 "Thermal pad - Pad Pad - ... internally connected to GND."'),
    },
    'TRF3722': {  # TRF3722IRGZR, VQFN-48 + pad
        '1': ('PD', 0, 0.8, '%s:235 "PD 1 I LO Div, TX Div, modulator power down (High = PD)"; :515 "VIL Low Level Input Voltage 0 0.8 V" (tied to GND: on)' % _TRF),
        '4': ('VCC_DIG', 3.0, 3.6, '%s:239 "VCC_DIG 4 3.3 V digital power supply"; ' % _TRF + _TRFV),
        '6': ('VCC_LO1', 3.0, 3.6, '%s:240 "VCC_LO1 6 3.3 V TX Div power supply"; ' % _TRF + _TRFV),
        '14': ('VCC_MOD1', 3.0, 3.6, '%s:242 "VCC_MOD1 14 3.3 V modulator power supply"; ' % _TRF + _TRFV),
        '16': ('VCC_MOD2', 3.0, 3.6, '%s:243 "VCC_MOD2 16 3.3 V modulator power supply"; ' % _TRF + _TRFV),
        '21': ('VCC_MOD3', 3.0, 3.6, '%s:244 "VCC_MOD3 21 3.3 V modulator power supply"; ' % _TRF + _TRFV),
        '23': ('VCC_MOD4', 3.0, 3.6, '%s:245 "VCC_MOD4 23 3.3 V modulator power supply"; ' % _TRF + _TRFV),
        '32': ('VCC_TK', 3.0, 5.5, '%s:247 "VCC_TK 32 3.3 V or 5 V VCO tank power supply"; :281 "5 V or 3.3 V power-supply voltage, VCC_TK 3 3.3/5 5.5 V"' % _TRF),
        '33': ('VCC_VCO', 3.0, 3.6, '%s:248 "VCC_VCO 33 3.3 V VCO power supply"; ' % _TRF + _TRFV),
        '35': ('VCC_LO2', 3.0, 3.6, '%s:241 "VCC_LO2 35 3.3 V LO Div power supply"; ' % _TRF + _TRFV),
        '42': ('VCC_PLL', 3.0, 3.6, '%s:246 "VCC_PLL 42 3.3 V PLL power supply"; ' % _TRF + _TRFV),
        '5': _TRFG(), '7': _TRFG(), '11': _TRFG(), '15': _TRFG(), '17': _TRFG(), '19': _TRFG(), '20': _TRFG(),
        '22': _TRFG(), '26': _TRFG(), '30': _TRFG(), '37': _TRFG(), '40': _TRFG(), '43': _TRFG(), '45': _TRFG(),
        '49': ('PWRPAD', 0, 0, '%s:3859 reference schematic "49 ... PWRPAD"; :4011-4012 "The PowerPAD must be tied to ground"' % _TRF),
        '9': _TRFN(), '12': _TRFN(), '13': _TRFN(), '24': _TRFN(), '25': _TRFN(), '36': _TRFN(),
        '28': ('NC', None, None, '%s:223 "NC 28 No connect; N/C or ground to paddle"' % _TRF),
    },
    'ADL5350': {  # ADL5350ACPZ-R7, LFCSP-8 2x3 + paddle (U702 r7, U802 r8)
        '2': ('GND2', 0, 0, 'ADL5350ACPZ-R7_C206667.txt:239 "2, 5, Paddle GND2, GND1, GND Device Common (DC Ground)."'),
        '5': ('GND1', 0, 0, 'ADL5350ACPZ-R7_C206667.txt:239 (as pin 2)'),
        '9': ('GND (paddle)', 0, 0, 'ADL5350ACPZ-R7_C206667.txt:239 (as pin 2)'),
        '4': ('NC (grounding recommended)', 0, 0, 'ADL5350ACPZ-R7_C206667.txt:241 "4, 7 NC No Connect. Grounding NC pins is recommended."'),
        '7': ('NC (grounding recommended)', 0, 0, 'ADL5350ACPZ-R7_C206667.txt:241 (as pin 4)'),
        '6': ('VPOS', 2.7, 3.5, 'ADL5350ACPZ-R7_C206667.txt:242 "6 VPOS Positive Supply Voltage for the Drain of the LO Buffer. A series RF choke is needed"; :104 "Supply Voltage 2.7 3 3.5 V"'),
    },
    'ADEX-10L+': {  # Mini-Circuits passive diode-ring mixer, CD542
        '1': ('GROUND', 0, 0, 'ADEX-10L__C118997.txt:24 "GROUND 1,4,5"'),
        '4': ('GROUND', 0, 0, 'ADEX-10L__C118997.txt:24 "GROUND 1,4,5"'),
        '5': ('GROUND', 0, 0, 'ADEX-10L__C118997.txt:24 "GROUND 1,4,5"'),
    },
    'GALI-84+': {  # Mini-Circuits Darlington MMIC, SOT-89 (KiCad SOT-89-3: pad 2 is pin 2 and the tab, pin 4)
        '2': ('GND', 0, 0, 'GALI-84__C3193261.txt:56 "GND 2,4 Connections to ground."'),
        '3': ('RF-OUT and DC-IN', 5.4, 6.2, 'GALI-84__C3193261.txt:52 "RF-OUT and DC-IN 3"; :127 "Device Operating Voltage 5.4 5.8 6.2 V" (at :126 100 mA)'),
    },
    'MT3608': {  # MT3608, SOT-23-6 (Aerosemi)
        '2': ('GND', 0, 0, 'MT3608_C84817.txt:105 "GND 2 Ground Pin"'),
        '4': ('EN', 1.5, 24, 'MT3608_C84817.txt:110 "EN 4 ... When not used, connect EN to the input supply"; :137 "EN Input High Voltage 1.5 V"; :127 VIN max 24 V'),
        '5': ('VIN', 2.0, 24, 'MT3608_C84817.txt:112 "VIN 5 Input Supply Pin."; :127 "Operating Input Voltage 2 24 V"'),
        '6': ('NC', None, None, 'MT3608_C84817.txt:113 "NC 6 No Connect"'),
    },
    '74LVC2G17': {  # SN74LVC2G17DBVR, SOT-23-6
        '2': ('GND', 0, 0, 'SN74LVC2G17_ti.txt:121 "GND 2"'),
        '5': ('VCC', 1.65, 5.5, 'SN74LVC2G17_ti.txt:122 "VCC 5 Power Pin"; :170 "VCC Supply voltage Operating 1.65 5.5 V"'),
    },
    '25 MHz': {  # X901 TC32H4-25.000-33GNDTNL (Hang Crystal), 3.2 x 2.5 TCXO, HCMOS
        '2': ('Ground GND', 0, 0, 'TC32H4-25.000-33GNDTNL_C5119013.pdf page 1 pad table "2 Ground GND" (a picture; read from the rendered page)'),
        '4': ('Supply voltage Vcc', 3.135, 3.465, 'TC32H4 pad table "4 Supply voltage Vcc"; TC32H4-25.000-33GNDTNL_C5119013.txt:20 supply column "3.3V" with no tolerance: +-5 % is MEMORY (not checked against the data sheet)'),
    },
})

# ---- pairs and single RF lines, jack to chip --------------------------------------------------------------------
SERIES_C = {'C1009', 'C1010',            # MAX2871 RFOUTA+/- DC blocks to J1001 / J1003
            'C1007', 'C1311',            # REF IN to the MAX2871 and the TRF3722
            'C1305',                     # TRF3722 RFOUT 4.7 pF to J1303
            'C501', 'C502', 'C1201', 'C1202',   # LNA and gain block DC blocks
            'C703', 'C705', 'C706', 'C803', 'C805', 'C806'}   # ADL5350 RF, IF and LO couplings
PAIRS = [
    # MAX2871 (r10): the two open-collector outputs to their own jacks
    ('r10 OUT A+ J1001 -> RFOUTA+', ('J1001', '1'), ('U1002', r'RFOUTA\+'), ('U1002', r'RFOUTA-|RFOUTB')),
    ('r10 OUT A- J1003 -> RFOUTA-', ('J1003', '1'), ('U1002', r'RFOUTA-'), ('U1002', r'RFOUTA\+|RFOUTB')),
    # TRF3722 (r13): each baseband jack drives the + input; the - inputs only see the 910 / 75 bias
    ('r13 I IN J1301 -> BBI_P', ('J1301', '1'), ('U1301', r'BBI_P'), ('U1301', r'BBI_N|BBQ')),
    ('r13 Q IN J1302 -> BBQ_P', ('J1302', '1'), ('U1301', r'BBQ_P'), ('U1301', r'BBQ_N|BBI')),
    ('r13 RF OUT J1303 <- RFOUT', ('J1303', '1'), ('U1301', r'RFOUT'), ('U1301', r'LO_OUT')),
    # the 25 MHz reference: TCXO -> buffer -> REF OUT; REF IN -> both synthesizers
    ('r9 REF OUT J902 <- 1G17 Y', ('J902', '1'), ('U903', r'^4$|Y'), None),
    ('r9 TCXO OUT -> 1G17 A', ('X901', '3'), ('U903', r'^2$|A'), None),
    ('r10 REF IN J1002 -> MAX2871 REF_IN', ('J1002', '1'), ('U1002', r'REF_IN'), None),
    ('r10 REF IN J1002 -> TRF3722 REFIN', ('J1002', '1'), ('U1301', r'REFIN'), None),
    # mixers, LNA, gain block, filters
    ('r1 LO J101 -> ADEX LO', ('J101', '1'), ('U101', r'LO'), ('U101', r'^RF|^IF')),
    ('r1 RF J102 -> ADEX RF', ('J102', '1'), ('U101', r'^RF'), ('U101', r'LO|^IF')),
    ('r1 IF J103 -> ADEX IF', ('J103', '1'), ('U101', r'^IF'), ('U101', r'LO|^RF')),
    ('r7 RF J701 -> ADL5350 RF/IF', ('J701', '1'), ('U702', r'RF/IF'), ('U702', r'LOIN')),
    ('r7 LO J702 -> ADL5350 LOIN', ('J702', '1'), ('U702', r'LOIN'), ('U702', r'RF/IF')),
    ('r7 IF J703 -> ADL5350 RF/IF', ('J703', '1'), ('U702', r'RF/IF'), ('U702', r'LOIN')),
    ('r8 RF J801 -> ADL5350 RF/IF', ('J801', '1'), ('U802', r'RF/IF'), ('U802', r'LOIN')),
    ('r8 LO J802 -> ADL5350 LOIN', ('J802', '1'), ('U802', r'LOIN'), ('U802', r'RF/IF')),
    ('r8 IF J803 -> ADL5350 RF/IF', ('J803', '1'), ('U802', r'RF/IF'), ('U802', r'LOIN')),
    ('r5 IN J501 -> QPL9547 RF_IN', ('J501', '1'), ('U501', r'RF_IN'), ('U501', r'RF_OUT')),
    ('r5 OUT J502 <- QPL9547 RF_OUT', ('J502', '1'), ('U501', r'RF_OUT'), ('U501', r'RF_IN')),
    ('r12 IN J1201 -> GALI IN', ('J1201', '1'), ('U1201', r'IN'), ('U1201', r'OUT')),
    ('r12 OUT J1202 <- GALI OUT', ('J1202', '1'), ('U1201', r'OUT'), ('U1201', r'IN')),
    ('r2 IN J201 -> LFB212 IN', ('J201', '1'), ('FL201', r'IN'), ('FL201', r'OUT')),
    ('r2 OUT J202 <- LFB212 OUT', ('J202', '1'), ('FL201', r'OUT'), ('FL201', r'IN')),
    ('r4 IN J401 -> B39921 IN', ('J401', '1'), ('FL401', r'IN'), ('FL401', r'OUT')),
    ('r4 OUT J402 <- B39921 OUT', ('J402', '1'), ('FL401', r'OUT'), ('FL401', r'IN')),
    # the Pmod plug (pad = JLC numbering; Pmod pin = 13 - pad rule of scripts/check_outputs.py) to the SPI pins
    ('Pmod IO1 -> MAX2871 MUX', ('J1004', '2'), ('U1002', r'MUX'), None),
    ('Pmod IO2 -> MAX2871 DATA', ('J1004', '4'), ('U1002', r'DATA'), ('U1002', r'CLK|LE')),
    ('Pmod IO2 -> TRF3722 DATA', ('J1004', '4'), ('U1301', r'DATA'), ('U1301', r'CLK|LE')),
    ('Pmod IO3 -> MAX2871 CLK', ('J1004', '6'), ('U1002', r'CLK'), ('U1002', r'DATA|LE')),
    ('Pmod IO3 -> TRF3722 CLK', ('J1004', '6'), ('U1301', r'CLK'), ('U1301', r'DATA|LE')),
    ('Pmod IO4 -> MAX2871 LE', ('J1004', '8'), ('U1002', r'LE'), ('U1301', r'LE')),
    ('Pmod IO5 <- TRF3722 RDBK', ('J1004', '1'), ('U1301', r'RDBK'), None),
    ('Pmod IO6 -> TRF3722 LE', ('J1004', '3'), ('U1301', r'LE'), ('U1002', r'LE')),
]
