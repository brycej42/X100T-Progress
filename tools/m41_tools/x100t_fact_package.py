# SPDX-License-Identifier: GPL-2.0-or-later
"""M41: the X100T 1.11 fact package for upstream's film library (decomp/mods/lib/films) and still passes
(decomp/mods/lib/still-passes). Every value is re-derived from the X100T firmware image on each run; emulator
observations are cited from recorded runs. Writes reports/m41-prov/x100t_fact_package.json.

Upstream requirements read with read-only gh api (the private upstream repository main, 2026-11-28): lib/films/lib.json symbols and
target_libs; lib/films/brackets-paired and brackets-per-mode lib.json; lib/films/stock_inputs.py (BRACKET_LAYOUTS
{6: paired, 3: per-mode} and the per-mode setter rule); lib/still-passes/lib.json target_fields; lib/still-fused/
PORTING.md; tools/bringup/mod_target.py DECLARED_TARGET_FIELDS. Nothing upstream is copied; this tool applies the
documented rules independently. Offline; no camera.

Usage: python reports/m41_tools/x100t_fact_package.py"""
import difflib
import json
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports'), str(DEV / 'reports/m17_tools')]
from x100t_dev import stock_image  # noqa: E402
from m27_tools import witness_independent as W  # noqa: E402

OUT = DEV / 'reports/m41-prov/x100t_fact_package.json'
FIRMWARE_SHA256 = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
SLOT_TABLE, FILM_SETTING, BRACKET_SETTINGS = 0xb58580, 0x193, (0x195, 0x196, 0x197)
KEYS, RULES = 0xa750d4, 0xa752a8
SET_FSIM, INITIALIZER, X70_INITIALIZER, X70_SET_FSIM = 0x9031fc, 0x911c20, 0x90c134, 0x8fe3f4
X70_KEYS, X70_RULES = 0xa6bfa0, 0xa6c18c
UPSTREAM_BRACKET_SETTER = 0x90381c  # upstream facts.json (main, blob 177f093f) ui_input_set_film_simulation_bracket, call-site
MAP_SETTING_CODE = 0x8a1600
TIMER_INIT = (0x40c3c, 0x40c48)
RAFS = ('reports/custom-run/raw-b/DSCF0001.RAF', 'reports/custom-run/raw-jpeg/DSCF0001.RAF')


def units(firmware_id, roles=None):
    image = stock_image.load(firmware_id)
    regions = [r for r in image.regions if roles is None or r.role in roles]
    return image, W.Units([('%s-%x' % (r.role, r.address), r.address, bytes(r.data)) for r in regions])


def text(u, a):
    i = u.ins(a)
    return (i.mnemonic, i.op_str) if i else (None, None)


def entry_of(u, a):
    while True:
        i = u.ins(a)
        if i and i.mnemonic == 'push' and 'lr' in i.op_str:
            return a
        a -= 4


def body(u, start, limit=4000):
    names, a = [], start
    for _ in range(limit):
        i = u.ins(a)
        if i is None:
            break
        names.append(i.mnemonic)
        if i.mnemonic.startswith('pop') and 'pc' in i.op_str and a > start:
            break
        a += 4
    return names


def setter_tail(u, setter):
    """Upstream's per-mode setter rule: a pop {r4, r5, fp, pc} return, a movw/movt r3 base three words before it,
    and str r4, [r3, #offset] just before it."""
    tail = [text(u, setter + 4 * k) for k in range(64)]
    end = tail.index(('pop', '{r4, r5, fp, pc}'))
    lo, hi = text(u, setter + 4 * (end - 3)), text(u, setter + 4 * (end - 2))
    base = int(re.match(r'r3, #(\S+)', lo[1])[1], 0) | int(re.match(r'r3, #(\S+)', hi[1])[1], 0) << 16
    store = re.fullmatch(r'r4, \[r3, #(0x[0-9a-f]+)\]', tail[end - 1][1])
    return dict(setter=hex(setter), instructions=end + 1, base=hex(base), offset=hex(int(store[1], 16)),
                field=hex(base + int(store[1], 16)), return_instruction='pop {r4, r5, fp, pc}')


def per_mode_setters(u):
    rows = []
    for name, base, data in u.units:
        for off in range(0, len(data), 4):
            i = u.ins(base + off)
            rows.append((base + off, i.mnemonic if i else '?', i.op_str if i else ''))
    found = {}
    for code in BRACKET_SETTINGS:
        hits = []
        for n in range(len(rows) - 8):
            w = rows[n:n + 9]
            if ((w[0][1], w[0][2]) == ('movw', 'r0, #%#x' % code) and (w[3][1], w[3][2]) == ('mov', 'r1, r0')
                    and (w[4][1], w[4][2]) == ('movw', 'r0, #%#x' % code) and w[7][1] == 'bl' and w[8][1] == 'bl'):
                hits.append(dict(site=hex(w[0][0]), map=w[7][2], setter=w[8][2]))
        found[hex(code)] = hits
    return found


def materializations(u, address):
    """Every movw/movt pair (same register, movt within three words) that forms the address."""
    lo, hi, out = '#%#x' % (address & 0xffff), '#%#x' % (address >> 16), []
    for name, base, data in u.units:
        for off in range(0, len(data) - 4, 4):
            i = u.ins(base + off)
            if i and i.mnemonic == 'movw' and i.op_str.endswith(', ' + lo):
                reg = i.op_str.split(',')[0]
                for d in range(1, 4):
                    j = u.ins(base + off + 4 * d)
                    if j and j.mnemonic == 'movt' and j.op_str == '%s, %s' % (reg, hi):
                        out.append(base + off)
                        break
    return out


def consumer(u, x70, address, x70_address):
    sites, x70_sites = materializations(u, address), materializations(x70, x70_address)
    entry, x70_entry = sorted({entry_of(u, a) for a in sites}), sorted({entry_of(x70, a) for a in x70_sites})
    result = dict(sites=[hex(a) for a in sites], consumers=[hex(e) for e in entry],
                  x70_sites=[hex(a) for a in x70_sites], x70_consumers=[hex(e) for e in x70_entry])
    if len(entry) == 1 and len(x70_entry) == 1:
        a, b = body(u, entry[0]), body(x70, x70_entry[0])
        result.update(instructions=len(a), x70_instructions=len(b),
                      x70_mnemonic_similarity=round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 3))
    return result


def raf_preview(path):
    data = (DEV / path).read_bytes()
    offset, length = struct.unpack('>II', data[84:92])
    jpeg, i = data[offset:offset + length], 2
    while i < len(jpeg) - 9:
        if jpeg[i] != 0xFF:
            i += 1
            continue
        marker = jpeg[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack('>HH', jpeg[i + 5:i + 9])
            return dict(run=path, magic=data[:16].decode('latin1'), jpeg_offset=hex(offset), width=width, height=height)
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack('>H', jpeg[i + 2:i + 4])[0]
    raise ValueError('no frame header in the RAF preview')


def main():
    image, u = units('x100t-111', ('resident', 'resident-module'))
    _, kernel = units('x100t-111', ('kernel',))
    x70_image, x70 = units('x70-110', ('resident', 'resident-module'))
    slots = []
    for name, setting in [('ui_film_conversion_slot', FILM_SETTING)] + [
            ('ui_film_bracket_%d_conversion_slot' % k, s) for k, s in enumerate(BRACKET_SETTINGS)]:
        slot = SLOT_TABLE + setting * 4
        table = image.u32(slot)
        rows = [list(struct.unpack('<4I', image.read(table + 16 * k, 16))) for k in range(15)]
        slots.append(dict(fact=name, address=hex(slot), what='pointer slot (a data word holding a table address)',
                          setting=hex(setting), points_to_table=hex(table),
                          table_rows_0_to_13=[r[0] for r in rows[:14]] == list(range(14)),
                          table_terminator_ffff=rows[14] == [0xffff] * 4))
    setters = per_mode_setters(u)
    tails = [setter_tail(u, int(h[0]['setter'][1:], 16)) for h in setters.values() if len(h) == 1]
    fsim = setter_tail(u, SET_FSIM)
    film_library = dict(
        facts=slots + [
            dict(fact='ui_film_compatibility_keys', address=hex(KEYS), what='table (12 words)',
                 loaded_by='%s %s at 0x8a1e1c' % text(u, 0x8a1e1c), consumer=consumer(u, x70, KEYS, X70_KEYS),
                 words=[image.u32(KEYS + 4 * k) for k in range(12)], x70_words=[x70_image.u32(X70_KEYS + 4 * k) for k in range(12)],
                 note='contents differ from the X70 (body film lists differ); identity rests on the single shared consumer'),
            dict(fact='ui_film_compatibility_rules', address=hex(RULES), what='table (0x68 bytes)',
                 loaded_by='%s %s at 0x8a1e24' % text(u, 0x8a1e24), consumer=consumer(u, x70, RULES, X70_RULES),
                 words=list(struct.unpack('<26I', image.read(RULES, 0x68))),
                 x70_words=list(struct.unpack('<26I', x70_image.read(X70_RULES, 0x68))),
                 note='contents differ from the X70; same first two words (4, 6)'),
            dict(fact='ui_input_set_fsim', address=hex(SET_FSIM), what='function', tail=fsim,
                 x70_mnemonic_similarity=round(difflib.SequenceMatcher(None, body(u, SET_FSIM), body(x70, X70_SET_FSIM)).ratio(), 3)),
            dict(fact='ui_initialize_record_settings', address=hex(INITIALIZER), what='function (paired record-settings initializer)',
                 needed_by='films/brackets-per-mode', entry_of_setter_sites=hex(entry_of(u, int(setters['0x195'][0]['site'], 16))),
                 x70_counterpart=hex(X70_INITIALIZER), instructions=len(body(u, INITIALIZER)), x70_instructions=len(body(x70, X70_INITIALIZER)),
                 x70_mnemonic_similarity=round(difflib.SequenceMatcher(None, body(u, INITIALIZER), body(x70, X70_INITIALIZER), autojunk=False).ratio(), 3))],
        bracket_layout=dict(
            slots=3, upstream_rule='stock_inputs.BRACKET_LAYOUTS {6: paired, 3: per-mode}', layout='per-mode',
            proposed_target_lib='films/brackets-per-mode (as x30-103), not films/brackets-paired (needs slots 3-5 and '
                                'ui_input_set_film_simulation_bracket, which the X100T does not have)',
            setter_pattern_hits=setters, setter_tails=tails,
            upstream_ui_input_set_film_simulation_bracket=dict(
                address=hex(UPSTREAM_BRACKET_SETTER), tail=setter_tail(u, UPSTREAM_BRACKET_SETTER),
                note='a one-argument setter of ui_input_settings+0x16c; the X70 paired setter 0x8fe464 instead reads setting 0x19b'
                     ' and indexes a word by it (two arguments in effect), so the X100T function is not a paired setter'),
            one_contiguous_word_array=[int(t['field'], 16) for t in tails] == [int(tails[0]['field'], 16) + 4 * k for k in range(3)],
            same_base_as_ui_input_set_fsim=all(t['base'] == fsim['base'] for t in tails)))
    timer = [text(kernel, a) for a in range(TIMER_INIT[0], TIMER_INIT[1] + 4, 4)]
    still = dict(
        still_plane_max_width=dict(value=4896, status='measured, L 3:2', evidence='emulator warp-source plane (src/x100t_dev/plane_probe.py, X100T_JPEG_SEAM.md)'),
        still_plane_max_height=dict(value=3264, status='measured, L 3:2', evidence='as width'),
        still_plane_max_pitch=dict(value=9888, status='measured, L 3:2', evidence='as width; 4896 * 2 + 96'),
        still_raf_preview_width=dict(value=1920, status='observed', evidence=[raf_preview(p) for p in RAFS]),
        still_timer_reload=dict(value=30000, status='static + observed',
                                evidence=dict(kernel_timer_init=['%#x %s %s' % (TIMER_INIT[0] + 4 * k, *t) for k, t in enumerate(timer)],
                                              register='0xfff91004 (reload), control 0xfff91008; block 0xfff91000',
                                              emulator='exr2-system-timers reload 30000 (m38-crash-fixed-state-full state dump)')),
        uncached_alias=dict(value='0x40000000', status='upstream registry: inferred from X70-family firmware, not verified on X100T',
                            supporting='X100T firmware addresses data through 0x4xxxxxxx aliases (F03 0x449c4000, section table 0x408a0040)'),
        kernel_tick_word_address=dict(value=None, status='UNKNOWN', note='not one of the five; the X-E2 value 0xfff004c4 is not formed in X100T kernel code'),
        limits=['plane fields measured for L 3:2 (and RAW+JPEG preview) only; upstream asks for every IMAGE SIZE, aspect and RAW+JPEG'])
    out = dict(schema='x100t-fact-package-1', firmware='x100t-111', firmware_sha256=FIRMWARE_SHA256,
               film_library=film_library, still_passes=still)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(slots=[(s['fact'], s['address'], s['table_rows_0_to_13']) for s in slots],
                          per_mode=film_library['bracket_layout']['one_contiguous_word_array'],
                          same_base=film_library['bracket_layout']['same_base_as_ui_input_set_fsim'])))


if __name__ == '__main__':
    main()
