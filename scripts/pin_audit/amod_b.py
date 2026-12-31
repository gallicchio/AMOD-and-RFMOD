"""Pin audit config: AMOD-B (~/pcbs/AMOD-and-RFMOD, rev A, not yet ordered per README line 12).
Netlist out/amod_b.net (2026-10-29 21:37:21, 4 s newer than hardware/amod_b.kicad_sch, and identical in parts, nets and
pin functions to a fresh kicad-cli export of that schematic on 2026-11-16).  Sources: see _common.py.
The LSM6DSO data sheet could not be fetched (st.com returned nothing): its rows are MEMORY.  The MT6701's were MEMORY
until the parent found MagnTek's sheets on 2026-11-16 (see the MT6701 table).
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_b.net')

MEM = 'MEMORY (not checked against the data sheet)'

RAILS = dict(RAILS_BASE)
RAILS.update({
    # VMOT: a diode OR of +5V through D203 (SS34, anode +5V, cathode VMOT) and the 5-12V jack J202 through D202 (SS34);
    # SS34 VF <= 0.55 V at 3 A (other_SS34_C8678.txt:74).  Low end, USB alone: 4.65 - 0.55 = 4.10 V.  High end: the
    # jack's 12 V (its value '5-12V'; D201 SMBJ12A clamps above it): 4.10-12.0 V.  Not entered in RAILS: no tabled
    # pin sits on VMOT (only the INA181's IN-), and a rail stops the pair walk, which must cross VMOT for b12.
    # VMB: VMOT through R1201 0.1 ohm (the b12 shunt) at up to 1.2 A (HANDBOOK_amod_b b12: +-1.2 A): -0.12 V.
    '/VMB': (3.98, 12.0),
    # b3_AVDD: the DRV8311H's own 3.3 V LDO (fed from VIN_AVDD = VMB).  fetched_drv8311.txt:507-519: 3.15-3.45 V with
    # VIN_AVDD > 4.5 V; 3.0-3.6 V for 3.5 <= VIN_AVDD <= 4.5 V at <= 35 mA.  Its load: TLV3501 (3.2 mA), CSAREF (<= 3 mA),
    # R304 47k: well under 35 mA.  VMB can be 3.98 V on USB alone, so 3.0-3.6 V.
    '/b3_AVDD': (3.0, 3.6),
    # b3_VS: Q301 (AO3401A) source on +5V -> switched(+5V); it feeds only R305 (nSLEEP's divider)
    '/b3_VS': switched(RAIL_5V),
    # b3_NSLP: R305 10k from b3_VS, R306 100k to GND: VS x 100/110 = 4.22-4.77 V
    '/b3_NSLP': (4.22, 4.77),
    # b12_RFN: R1202 1k from +5V, R1203 1k to GND: +5V / 2 = 2.325-2.625 V
    '/b12_RFN': (2.32, 2.63),
})

PARTS = dict(COMMON_PARTS)
PARTS['INA181'] = dict(PARTS['INA181'], **{
    '5': ('REF', 0, 5.5, 'INA181A1IDBVR_C2058943.txt:229 "REF 5 Analog input Reference input"; :320 "REF1 ... reference voltage, 0 to VS" (INA2181 row of the same table set; VS <= 5.5)'),
})
PARTS.update({
    'DRV8311H': {  # DRV8311HRRWR, WQFN-24 (RRW) + thermal pad (25)
        '7': ('VIN_AVDD', 3, 20, 'fetched_drv8311.txt:378 "VIN_AVDD 7 7 7 PWR Supply input for AVDD"; :443 "VIN_AVDD AVDD regulator input pin voltage 3 12 20 V"'),
        '8': ('VM', 3, 20, 'fetched_drv8311.txt:374 "VM 8 8 8 PWR"; :442 "VVM Power supply voltage 3 12 20 V"'),
        '9': ('PGND', 0, 0, 'fetched_drv8311.txt:373 "PGND 9 9 9 PWR Device power ground"'),
        '16': ('AGND', 0, 0, 'fetched_drv8311.txt:292 "AGND 16 16 16 PWR Device analog ground"'),
        '25': ('PAD', 0, 0, 'fetched_drv8311.txt:380-382 "Thermal pad PWR Must be connected to PGND."'),
        '17': ('AVDD', 3.0, 3.6, 'fetched_drv8311.txt:294 "AVDD 17 ... 3.3V regulator output"; :507-519 VAVDD 3.15-3.45 V (VIN_AVDD > 4.5 V), 3.0-3.6 V (3.5-4.5 V)'),
        '2': ('CSAREF', 2.0, 3.6, 'fetched_drv8311.txt:300 "CSAREF 2 2 2 PWR Current sense amplifier power supply input and reference"; :451 "VCSAREF CSA refernce input Voltage 2 3.6 V"'),
        '24': ('nSLEEP', 1.65, 5.5, 'fetched_drv8311.txt:346 "nSLEEP 24 ... logic low ... sleep"; :558 "VIH Input logic high voltage 1.65 5.5 V"; :447 "VIN Logic input voltage -0.1 5.5 V"'),
        # four-level straps left open = Hi-Z, a legal level (fetched_drv8311.txt:584 "VL3 Input mode 3 voltage Hi-Z"):
        '23': ('NC', None, None, 'MODE open = Hi-Z: fetched_drv8311.txt:1436-1440 "Mode pin Hi-Z ... 3x Mode"; :1533 "keep the MODE pin to Hi-Z" (the design is 3x PWM)'),
        '21': ('NC', None, None, 'GAIN open = Hi-Z: fetched_drv8311.txt:709-710 "GAIN pin to Hi-Z (HW Variant) 1 V/A" (the handbook says 1 V/A)'),
        '22': ('NC', None, None, 'SLEW open = Hi-Z: fetched_drv8311.txt:635 "SLEW pin to Hi-Z (HW Variant)" (a listed setting)'),
    },
    'MT6701': {  # MT6701CT-STD-R, SOIC-8.  Rows from MagnTek's English data sheet Rev 0.1 (2020.03), fetched (parent,
        # 2026-11-16) from https://voltiq.ru/datasheets/MT6701.pdf as fetched_mt6701.txt; MODE (pin 2, open on the board)
        # has a "内置200KΩ 上拉电阻" (built-in 200 kohm pull-up) in MagnTek's Chinese Rev 1.8 (fetched_mt6701_cn.txt:121-122,
        # https://atta.szlcsc.com/upload/public/pdf/source/20240409/995E18415A669787D9A549675AADF1FD.pdf), so open = high =
        # I2C/SSI, which Figure 23 (SSI reference circuit, p.22) gets by tying pin 2 to VDD.  Not tabled: the engine's
        # only open-pin row is 'NC'.
        '1': ('VDD', 3.0, 5.5, 'fetched_mt6701.txt:118 "VDD 1 Power Supply 3.3~5.0V Supply"; :261 "VDD Supply Voltage 3.0 3.3~5.0 5.5 V"'),
        '4': ('GND', 0, 0, 'fetched_mt6701.txt:121 "GND 4 Power Supply Ground"'),
    },
    'LSM6DSO': {  # LSM6DSOTR, LGA-14
        '8': ('VDD', 1.71, 3.6, MEM + ': VDD 1.71-3.6 V'),
        '5': ('VDDIO', 1.62, 3.6, MEM + ': VDDIO 1.62-3.6 V'),
        '6': ('GND', 0, 0, MEM + ': pins 6, 7 GND'),
        '7': ('GND', 0, 0, MEM + ': pins 6, 7 GND'),
        '2': ('SDx', 0, 0, MEM + ': SDx (aux I2C data) "connect to VDDIO or GND" when unused'),
        '3': ('SCx', 0, 0, MEM + ': SCx (aux I2C clock) "connect to VDDIO or GND" when unused'),
    },
    '74LVC1G125': {  # SN74LVC1G125DBVR, SOT-23-5 (DBV)
        '5': ('VCC', 1.65, 5.5, 'SN74LVC1G125DBVR_C23654.txt:23-24 DBV "OE 1 5 VCC"; :133-134 "Operating 1.65 5.5 VCC Supply voltage"'),
        '3': ('GND', 0, 0, 'SN74LVC1G125DBVR_C23654.txt:30 DBV "GND 3 4 Y"'),
    },
    'INA240': {  # INA240A1DR, SOIC-8 (D)
        '6': ('VS', 2.7, 5.5, 'fetched_ina240.txt:190 "VS 5 6 - Power supply, 2.7 V to 5.5 V"; :234 "VS Operating supply voltage 2.7 5.5 V"'),
        '2': ('GND', 0, 0, 'fetched_ina240.txt:177 "GND 4 2 Analog Ground"'),
        '4': ('NC (may be grounded)', 0, 0, 'fetched_ina240.txt:180 "NC 1 4 - Reserved. Connect to ground or leave floating"'),
        '7': ('REF1', 0, 5.5, 'fetched_ina240.txt:185 "REF1 7 7 Analog input"; :278 "Reference input range 0 VS V"'),
        '3': ('REF2', 0, 5.5, 'fetched_ina240.txt:188 "REF2 6 3 Analog input"; :278 "Reference input range 0 VS V"'),
    },
})

PAIRS = [
    # b12: the bus shunt R1201 (VMOT -> VMB).  By design IN+ is on the LOAD side (VMB) and IN- on the supply side, with
    # REF = 2.5 V, so the INA181's output falls with current; b12's OPA810 inverts it back (I = +1 V/A, see the report).
    ('b12 shunt VMOT side -> INA181 IN-', ('R1201', '1'), ('U1201', r'^-'), ('U1201', r'^\+')),
    # (the VMB side cannot be walked: VMB is a rail, which stops the walk; read from the netlist: U1201.3 IN+ on /VMB)
    ('b12 INA181 OUT -> OPA810 -IN (inverting)', ('U1201', '1'), ('U1202', r'^-IN'), ('U1202', r'^\+IN')),
    # b11: the phase-A shunt R1101 (PHA = driver side, PHAM = motor side); INA240 IN+ on the motor side
    ('b11 shunt motor side -> INA240 IN+', ('R1101', '2'), ('U1101', r'^\+'), ('U1101', r'^-')),
    ('b11 shunt driver side -> INA240 IN-', ('R1101', '1'), ('U1101', r'^-'), ('U1101', r'^\+')),
    ('b11 INA240 OUT -> OPA810 -IN (inverting)', ('U1101', '5'), ('U1102', r'^-IN'), ('U1102', r'^\+IN')),
    # b10, b7: sensor outputs into difference amplifiers' + inputs (non-inverting by design)
    ('b10 hall A -> OPA810 +IN', ('U503', '2'), ('U1001', r'^\+IN'), ('U1001', r'^-IN')),
    ('b10 hall B -> OPA810 +IN', ('U502', '2'), ('U1002', r'^\+IN'), ('U1002', r'^-IN')),
    ('b7 MT6701 OUT -> OPA810 +IN', ('U501', '3'), ('U701', r'^\+IN'), ('U701', r'^-IN')),
    # b9 transimpedance, b8 charge amplifier: into -IN by design
    ('b9 QRE1113 collector -> OPA810 -IN', ('U504', '3'), ('U901', r'^-IN'), ('U901', r'^\+IN')),
    ('b8 piezo -> OPA810 -IN', ('J802', '1'), ('U801', r'^-IN'), ('U801', r'^\+IN')),
    # b4: phase dividers into the OPA2171's two followers (A on pin 3, B on pin 5)
    ('b4 OUTA -> OPA2171 +IN A (pin 3)', ('U301', '10'), ('U401', r'^\+_3$'), ('U401', r'^\+_5$')),
    ('b4 OUTB -> OPA2171 +IN B (pin 5)', ('U301', '11'), ('U401', r'^\+_5$'), ('U401', r'^\+_3$')),
    # b3: the CSA outputs to their jacks (IA = J303, IB = J302 by the nets' names)
    # rev B: each sense output into its own half of U303 (OPA2171), whose output (pin 1 or 7) goes to its jack through 49.9 ohm
    ('b3 SOA -> OPA2171 A +', ('U301', '5'), ('U303', r'^\+_3'), ('U303', r'^\+_5')),
    ('b3 IA jack J303 <- OPA2171 A', ('J303', '1'), ('U303', r'_1$|^-_2'), ('U303', r'_7$|^-_6')),
    ('b3 SOB -> OPA2171 B +', ('U301', '4'), ('U303', r'^\+_5'), ('U303', r'^\+_3')),
    ('b3 IB jack J302 <- OPA2171 B', ('J302', '1'), ('U303', r'_7$|^-_6'), ('U303', r'_1$|^-_2')),
    # the motor terminal: "C, B, A from the left" (handbook); pin 3 reaches OUTA through the b11 shunt
    ('motor pin 1 <- DRV8311 OUTC', ('J304', '1'), ('U301', r'^OUTC'), ('U301', r'^OUT[AB]')),
    ('motor pin 2 <- DRV8311 OUTB', ('J304', '2'), ('U301', r'^OUTB'), ('U301', r'^OUT[AC]')),
    ('motor pin 3 <- DRV8311 OUTA (via R1101)', ('J304', '3'), ('U301', r'^OUTA'), ('U301', r'^OUT[BC]')),
]
