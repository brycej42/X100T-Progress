# SPDX-License-Identifier: GPL-2.0-or-later
"""X100T 1.11 values for the symbols upstream's film library needs (decomp/mods/lib/films/lib.json on the private upstream repository
main, read 2026-11-28: ui_film_compatibility_keys, ui_film_compatibility_rules, ui_film_conversion_slot,
ui_film_bracket_0/1/2_conversion_slot, ui_input_set_fsim). a private upstream change lists the X100T film mods as blocked on the
bracket slots. This project located these values for its own emulator mod (src/x100t_dev/film_menu.py,
X100T_BRACKET_REPORT.md); this tool re-derives each from the firmware bytes alone, with checks that do not use the
emulator, and compares each with the X70 1.10 value the same symbol has in upstream's facts (literal-identical there).

Writes reports/m40-prov/x100t_film_lib_facts.json. Offline; reads the firmware images only. Prepared for a possible
upstream contribution; nothing is submitted. No camera.

Usage: python reports/m40_tools/x100t_film_facts.py"""
import difflib
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports'), str(DEV / 'reports/m17_tools')]
from x100t_dev import stock_image  # noqa: E402
from m27_tools import witness_independent as W  # noqa: E402

OUT = DEV / 'reports/m40-prov/x100t_film_lib_facts.json'
FILM_SETTING, BRACKET_SETTINGS = 0x193, (0x195, 0x196, 0x197)
SLOT_TABLE = 0xb58580                      # slot word = SLOT_TABLE + setting * 4
CONVERSION_ROWS = 14
KEYS, RULES, COLUMNS = 0xa750d4, 0xa752a8, 12
KEY_SITES = {'keys': 0x8a1e1c, 'rules': 0x8a1e24}
SET_FSIM = 0x9031fc
# X70 1.10 values of the same symbols (the private upstream repository firmware/x70/1.10/facts.json, grade literal-identical / identical).
X70 = dict(ui_film_compatibility_keys=0xa6bfa0, ui_film_compatibility_rules=0xa6c18c, ui_film_conversion_slot=0xb55be8,
           ui_film_bracket_0_conversion_slot=0xb55bf4, ui_film_bracket_1_conversion_slot=0xb55bf8,
           ui_film_bracket_2_conversion_slot=0xb55bfc, ui_input_set_fsim=0x8fe3f4)


def units(firmware_id):
    image = stock_image.load(firmware_id)
    return image, W.Units([('%s-%x' % (r.role, r.address), r.address, bytes(r.data)) for r in image.regions])


def code_words_equal(u, value):
    """Executable addresses whose 32-bit word equals `value` (literal pools)."""
    hits = []
    for name, base, data in u.units:
        for off in range(0, len(data) - 3, 4):
            if struct.unpack_from('<I', data, off)[0] == value:
                hits.append(base + off)
    return hits


def function_shape(u, start, limit=64):
    out, a = [], start
    for _ in range(limit):
        i = u.ins(a)
        if i is None:
            break
        out.append(i.mnemonic)
        if (i.mnemonic == 'bx' and i.op_str == 'lr') or (i.mnemonic.startswith('pop') and 'pc' in i.op_str):
            break
        a += 4
    return out


def slot_fact(image, u, setting, name):
    slot = SLOT_TABLE + setting * 4
    target = image.u32(slot)
    rows = [image.u32(target + 16 * k) for k in range(CONVERSION_ROWS)]
    return dict(symbol=name, address=hex(slot), setting=hex(setting), kind='data',
                checks=dict(rule='slot = %#x + setting * 4' % SLOT_TABLE,
                            points_to=hex(target), conversion_rows_0_to_13=rows == list(range(CONVERSION_ROWS)),
                            code_literal_references=[hex(a) for a in code_words_equal(u, slot)][:8]),
                x70_value=hex(X70[name]))


def main():
    image, u = units('x100t-111')
    x70_image, x70 = units('x70-110')
    facts = [slot_fact(image, u, FILM_SETTING, 'ui_film_conversion_slot')]
    facts += [slot_fact(image, u, s, 'ui_film_bracket_%d_conversion_slot' % k) for k, s in enumerate(BRACKET_SETTINGS)]
    keys = [image.u32(KEYS + 4 * k) for k in range(COLUMNS)]
    for name, address, site in (('ui_film_compatibility_keys', KEYS, KEY_SITES['keys']),
                                ('ui_film_compatibility_rules', RULES, KEY_SITES['rules'])):
        facts.append(dict(symbol=name, address=hex(address), kind='data',
                          checks=dict(loaded_by_code=[hex(a) for a in code_words_equal(u, address)][:8],
                                      reader_site=hex(site), reader_instruction='%s %s' % (u.ins(site).mnemonic, u.ins(site).op_str),
                                      keys_shape=(keys[:2] == [0, 0x24] and keys[-1] == 13) if name.endswith('keys') else None),
                          x70_value=hex(X70[name])))
    ours, theirs = function_shape(u, SET_FSIM), function_shape(x70, X70['ui_input_set_fsim'])
    facts.append(dict(symbol='ui_input_set_fsim', address=hex(SET_FSIM), kind='function',
                      checks=dict(instructions=len(ours), x70_instructions=len(theirs),
                                  mnemonic_similarity=round(difflib.SequenceMatcher(None, ours, theirs).ratio(), 3),
                                  first_instruction='%s %s' % (u.ins(SET_FSIM).mnemonic, u.ins(SET_FSIM).op_str)),
                      x70_value=hex(X70['ui_input_set_fsim'])))
    out = dict(schema='x100t-film-lib-facts-1', firmware='x100t-111', upstream_library='decomp/mods/lib/films (lib.json symbols)',
               facts=facts, notes=[
                   'The X100T has three film bracket slots (settings 0x195-0x197), the X70 six on one shared conversion '
                   'table; upstream main names bracket slots 0-2, which is the X100T count.',
                   'Values also used by this project\'s X100T emulator mod (film_menu.py); emulator bracket runs decode '
                   'pixel-identical to single shots of the same films (X100T_BRACKET_REPORT.md).',
                   'Not verified on a physical X100T.'])
    OUT.write_text(json.dumps(out, indent=1))
    for f in facts:
        print(f['symbol'], f['address'], json.dumps(f['checks'])[:220])


if __name__ == '__main__':
    main()
