# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 recorded evidence, read back: stock RAW CONVERSION on unmodified 1.11 (X100T_M82_STOCK_RAW_BEHAVIOR.md), the
a private upstream change setter audit (X100T_M82_SETTER_AUDIT.md), the playback hook words (X100T_M82_PLAYBACK_ACTIVATION.md) recomputed
from the firmware, and the static stack bounds (X100T_M82_STACK_MEASUREMENTS.md)."""
import json
import struct

from x100t_dev import still_effects as S

PROV = S.DEV / 'reports/m82-prov'
FRAMES = dict(l32=(4896, 3264), l169=(4896, 2760), l11=(3264, 3264), m32=(3456, 2304), m169=(3456, 1944),
              m11=(2304, 2304), s32=(2496, 1664))
CODES = dict(l32=1, l169=2, l11=3, m32=1, m169=2, m11=3, s32=1)


def test_stock_develops_every_size_to_l_3_2():
    rows = {r['shot']: r for r in json.loads((PROV / 'stock-raw/measure.json').read_text())}
    assert set(rows) == set(FRAMES)
    for shot, row in rows.items():
        assert tuple(row['original']['frame']) == tuple(row['original']['exif']) == FRAMES[shot]
        assert row['rafdata']['code_d4'] == CODES[shot] and row['rafdata']['sensor'] == [4936, 3296, 4944]
        assert tuple(row['raf_preview']['frame']) == (1920, 1280) and row['camera_id'] == 'X100T'
        for path in ('q', 'r') + (('x',) if 'x' in row else ()):
            assert tuple(row[path]['frame']) == tuple(row[path]['exif']) == (4896, 3264), (shot, path)
            assert row[path]['pixels'] == row['q']['pixels']        # REFLECT and a changed current size develop alike
        assert row['q_raf_unchanged'] and row['r_raf_unchanged']


def test_setter_pairs_verified_by_trace():
    rows = json.loads((PROV / 'upstream/setter-audit.json').read_text())
    upstream = [r for r in rows if r['upstream']]
    assert len(upstream) == 84 and sum(r['upstream_new'] for r in upstream) == 76
    assert all(r['upstream_verified'] for r in upstream)
    ours = [r for r in rows if r['ours']]
    assert len(ours) == 11 and all(r['ours_agrees'] for r in ours)


def test_hook_words_match_the_firmware(x100t):
    rows = json.loads((PROV / 'playback/hook-words.json').read_text())
    sites = {**S.PLAYBACK_SITES, **S.RAF_SITES}
    assert {int(r['site'], 16) for r in rows} == set(sites) and len(rows) == 8
    for site, (target, _) in sites.items():
        assert struct.unpack('<I', x100t.read(site, 4))[0] == struct.unpack('<I', S.bl(site, target))[0]


def test_static_stack_bounds_recorded():
    for name in ('static-arm.json', 'static-thumb.json', 'static-skin.json'):
        rows = {r['function']: r for r in json.loads((PROV / 'stack' / name).read_text())['rows']}
        assert rows['x100t_fx_begin']['bound'] <= 2048
        assert all(r['bound'] <= 2048 for r in rows.values() if r.get('linked'))
