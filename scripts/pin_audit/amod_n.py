"""Pin audit config: AMOD-and-RFMOD, AMOD-N (RF passives), rev A, not yet ordered (README line 12).
AMOD-N has no USB input: everything is powered from the host's Pmod 3.3 V (J803 pins 1, 2).
Data sheet sources: see _common.py (txt files in the 2026-11-16 scratch area, pdftotext -layout)."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_common.py')).read())

NETLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'amod_n.net')   # identical to a fresh kicad-cli export, 2026-11-16

# /PMOD_VCC: the host's 3.3 V on the Pmod plug (Pmod pins 6 and 12).  The ECP5-2ADC-2DAC host feeds it from its +3V3
# (a buck, L617; ECP5-2ADC-2DAC/build/netlist.net, J303/J304 pins 11-12); the Icepi Zero from its own 3.3 V.  Neither
# host's tolerance was derived here: +-5 % is assumed (3.135-3.465 V), which also covers the Pmod spec's 3.3 V.
PMOD_VCC = (3.135, 3.465)
RAILS = dict(RAILS_BASE)
RAILS.update({
    '/PMOD_VCC': PMOD_VCC,
    '/n9_VS': switched(PMOD_VCC),          # n9's AO3401A Q901 (S on PMOD_VCC) behind SW901
})

PARTS = dict(COMMON_PARTS)
_GND = 'PE43711B-Z_C470929.txt:1634 "4, 6-13, 15 GND Ground"'
PARTS.update({
    'PE43711': dict({  # PE43711B-Z, QFN-24 4x4
        '2': ('VDD', 2.3, 5.5, 'PE43711B-Z_C470929.txt:1630 "2 VDD Supply voltage"; :112 "Supply voltage, VDD 2.3 5.5 V"'),
        '25': ('GND', 0, 0, 'PE43711B-Z_C470929.txt:1657 "Pad GND Exposed pad: ground for proper operation"'),
    }, **{p: ('GND', 0, 0, _GND) for p in ('4', '6', '7', '8', '9', '10', '11', '12', '13', '15')}),
    'TCP-2-10+': {  # Mini-Circuits TCP-2-10+, case DB714
        '1': ('GROUND', 0, 0, 'Mini-Circuits TCP-2-10+ data sheet, pin connections: SUM 6, PORT 1 3, PORT 2 4, GROUND 1 (scripts/gen_footprints.py, tcp2_10)'),
    },
})

SERIES_C = {'C802', 'C803'}      # n8's DC blocks in the RF path (the PE43711's RF pins must sit at 0 V DC)
PAIRS = [
    # n8: RF1 is the attenuator's input, RF2 its output (PE43711B-Z_C470929.txt:1635 "5 RF1(2) RF1 port (RF input)",
    # :1637 "14 RF2(2) RF2 port (RF output)"); single-ended, so this is orientation, not polarity
    ('n8 IN jack -> PE43711 RF1', ('J801', '1'), ('U801', r'^RF1'), ('U801', r'^RF2')),
    ('n8 OUT jack <- PE43711 RF2', ('J802', '1'), ('U801', r'^RF2'), ('U801', r'^RF1')),
    # n3 splitter: SUM 6, PORT 1 3, PORT 2 4.  The two ports are alike (0 degrees), and the board has them crossed so that the
    # lines run straight; the 100 ohm between them is passed by the walk, so only SUM can be told apart.
    ('n3 SUM jack -> TCP-2-10 SUM (pin 6)', ('J301', '1'), ('U301', r'^S_'), ('U301', r'^[12]_')),
    ('n3 PORT 1 jack -> a TCP-2-10 port', ('J302', '1'), ('U301', r'^[12]_'), ('U301', r'^S_')),
    ('n3 PORT 2 jack -> a TCP-2-10 port', ('J303', '1'), ('U301', r'^[12]_'), ('U301', r'^S_')),
    # n10 TC1-1TG2+ (PRIMARY DOT 6, PRIMARY 4, SECONDARY DOT 1, SECONDARY 3, CT 2: TC1-1TG2__C3305009.txt:46-54):
    # dot to dot, so OUT's centre is in phase with IN; OUT's shell rides on the undotted secondary end (floating)
    ('n10 IN centre -> primary dot (6)', ('J1001', '1'), ('T1001', r'^P\._'), ('T1001', r'^P_')),
    ('n10 OUT centre <- secondary dot (1)', ('J1002', '1'), ('T1001', r'^S\._'), ('T1001', r'^S_')),
    ('n10 OUT shell <- secondary (3)', ('J1002', '2'), ('T1001', r'^S_'), ('T1001', r'^S\._')),
    # n11 TC4-1W+ (same pin assignment: TC4-1W__C879855.txt:24-30)
    ('n11 IN centre -> primary dot (6)', ('J1101', '1'), ('T1101', r'^P\._'), ('T1101', r'^P_')),
    ('n11 OUT centre <- secondary dot (1)', ('J1102', '1'), ('T1101', r'^S\._'), ('T1101', r'^S_')),
]
