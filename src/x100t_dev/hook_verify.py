# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare each film processing hook site between X70 1.10 and X100T 1.11.

The X100T candidate comes from Jake's location facts. The checks here are independent:
the BL at the site, its callee, the instructions around it and the register holding the context.
"""
import json
import struct
from pathlib import Path

import capstone

from . import stock_image

ROOT = stock_image.ROOT
OUTPUT = ROOT / '.tools/x100t-dev/reports/film-processing/hook-verification.json'
# hook name, stock routine, X70 BL offset, replacement, stock callee name
HOOKS = [
    ('translate', 'scan_set_option_108', 0xc, 'film_translate', 'scan_translate_option_group'),
    ('translate_filter', 'scan_set_option_114', 0xc, 'film_translate_filter', 'scan_translate_kind_8_9_10'),
    ('matrix', 'scan_compute_configuration_matrix', 0x80, 'film_matrix_thunk', 'scan_compute_configuration_words'),
    ('chroma_still', 'scan_compute_base_coefficients', 0xb8, 'film_chroma_thunk', 'scan_compute_four_key_values'),
    ('chroma_live', 'scan_compute_signed_coefficients', 0xc8, 'film_chroma_thunk', 'scan_compute_four_key_values'),
    ('gain_a', 'scan_serialize_configuration48', 0x110, 'film_export_value', 'scan_compute_export_value'),
    ('gain_b', 'scan_serialize_configuration48', 0x14c, 'film_export_value', 'scan_compute_export_value'),
    ('bands_serialize', 'scan_serialize_configuration', 0x270, 'film_luma_bands', 'scan_compute_paired_coefficients'),
    ('bands_paired', 'scan_update_paired_record', 0x14, 'film_luma_bands', 'scan_compute_paired_coefficients'),
    ('tone_forward', 'scan_forward_configuration_parts', 0x14, 'film_tone', 'scan_compute_blended_curve'),
    ('tone_parts', 'scan_compute_configuration_parts', 0x24, 'film_tone', 'scan_compute_blended_curve'),
    ('metadata', 'capture_store_selected_setting', 0xc, 'film_metadata', 'FUN_011c9000'),
]
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)


def symbols(path):
    return json.loads((ROOT / path).read_text())['facts']['mod_symbols']['value']['symbols']


def bls(image, start, size=0x600):
    """BL sites from a routine entry to its first return."""
    found, body = [], []
    for at in range(start, start + size, 4):
        word = image.u32(at)
        body.append(word)
        if word >> 24 == 0xeb:
            offset = (word & 0xffffff) << 2
            offset -= (1 << 26) if offset & (1 << 25) else 0
            found.append((at - start, (at + 8 + offset) & 0xffffffff))
        if at > start and (word & 0xffff0000 == 0xe8bd0000 and word & 0x8000 or word & 0x0fffffff == 0x012fff1e
                           and word >> 28 == 0xe):
            break
    return found, body


def text(image, at, count):
    return [f'{i.mnemonic} {i.op_str}' for i in MD.disasm(image.read(at, count * 4), at)]


def normalize(word):
    """Ignore fields that move between builds: BL targets and 16-bit immediates."""
    if word >> 24 == 0xeb or word >> 24 == 0xea or word >> 28 != 0xe:
        return word & 0xff000000
    if word & 0xfff00000 in (0xe3000000, 0xe3400000):
        return word & 0xfff0f000
    return word





def body(image, start, limit=0x2000):
    """Words from an entry to the last return before the next prologue."""
    words, returned = [], False
    for at in range(start, start + limit, 4):
        word = image.u32(at)
        if returned and word & 0xffff4000 == 0xe92d4000:
            break
        words.append(word)
        returned = returned or word & 0xffff8000 == 0xe8bd8000 or word == 0xe12fff1e
    return words


def callers(image, target):
    """Every BL in the code regions that reaches target."""
    found = []
    for region in image.code_regions():
        for offset in range(0, len(region.data) - 3, 4):
            word = struct.unpack_from('<I', region.data, offset)[0]
            if word >> 24 == 0xeb:
                delta = (word & 0xffffff) << 2
                delta -= (1 << 26) if delta & (1 << 25) else 0
                if (region.address + offset + 8 + delta) & 0xffffffff == target:
                    found.append(region.address + offset)
    return found


def main():
    x70, x100t = stock_image.load('x70-110'), stock_image.load('x100t-111')
    s70, s100 = symbols('firmware/x70/1.10/facts.json'), symbols('firmware/x100t/1.11/facts.json')
    rows = []
    for name, routine, offset, replacement, callee in HOOKS:
        a, b = s70[routine]['address'], s100[routine]['address']
        c70, body70 = bls(x70, a)
        c100, body100 = bls(x100t, b)
        at70 = dict(c70).get(offset)
        same = sum(normalize(p) == normalize(q) for p, q in zip(body70, body100))
        callee70, callee100 = s70[callee]['address'], s100[callee]['address']
        k70, k100 = body(x70, callee70), body(x100t, callee100)
        callee_same = sum(normalize(p) == normalize(q) for p, q in zip(k70, k100))
        routine_callers = [len(callers(x70, a)), len(callers(x100t, b))]
        rows.append(dict(hook=name, callee_words=[len(k70), len(k100), callee_same],
                         routine_callers=routine_callers, routine=routine, x70=hex(a), x100t=hex(b), x70_offset=hex(offset),
                         x70_callee=hex(at70) if at70 else None, x70_callee_name=callee,
                         x70_callee_located=hex(s70[callee]['address']) if callee in s70 else None,
                         x100t_callee_located=hex(s100[callee]['address']) if callee in s100 else None,
                         x100t_at_offset=hex(dict(c100).get(offset)) if offset in dict(c100) else None,
                         x70_bls=[(hex(o), hex(t)) for o, t in c70], x100t_bls=[(hex(o), hex(t)) for o, t in c100],
                         words=[len(body70), len(body100), same], grade=s100[routine].get('grade'),
                         x70_context=text(x70, a + offset - 16, 5), x100t_context=text(x100t, b + offset - 16, 5)))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r['hook'], r['routine'], r['x70'], r['x100t'], 'words', r['words'], 'grade', r['grade'])
        print('   callee words', r['callee_words'], 'routine callers', r['routine_callers'])
        print('   callee x70', r['x70_callee'], r['x70_callee_located'], 'x100t@off', r['x100t_at_offset'], 'loc', r['x100t_callee_located'])
        if r['words'][0] != r['words'][1] or r['words'][2] != r['words'][0]:
            print('   x70 bls ', r['x70_bls'][:10]); print('   x100 bls', r['x100t_bls'][:10])


if __name__ == '__main__':
    main()
