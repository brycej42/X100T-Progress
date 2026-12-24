# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 recorded evidence and firmware facts, read back: the EXR II kernel status writes a private upstream change corrects
(X100T_M83_THUMB2_QUALIFICATION.md), the upstream field claims M83 checked statically (X100T_M83_NOISE_REDUCTION.md,
X100T_M83_CUSTOM_SETTINGS_BKT.md), the build matrix and mem* review (X100T_M83_COMPILER_OPTIMIZATION.md), the
SMOOTH SKIN portrait measurements (X100T_M83_SMOOTH_SKIN_PORTRAITS.md), the playback measurements, the M81 RESIZE set
rerun, PROTECT, the mixed cards across a power cycle and the malformed files (X100T_M83_NATIVE_PLAYBACK.md;
reports/m83_tools/playback_gaps.py) and the M83 inventory, ledger and blocker database. Read only; no emulator."""
import json
import struct

from x100t_dev import stock_image
from x100t_dev import still_effects as S

PROV = S.DEV / 'reports/m83-prov'
LDMIA_RETURN = 0xe8fdd00f                     # ldmia sp!, {r0-r3, r12, lr, pc}^


def image():
    return stock_image.load('x100t-111')


def test_kernel_status_writes_are_stock_and_the_correction_only_widens_the_mask():
    im = image()
    for site, register in S.KERNEL_STATUS_WRITES.items():
        assert im.u32(site) == S.MSR_SPSR_CF | register       # msr spsr_cf, rN
        assert im.u32(site + 4) == LDMIA_RETURN                 # the exception return that follows
    assert S.MSR_SPSR_CF ^ S.MSR_SPSR_CXSF == 0x60000           # field mask c,f -> c,x,s,f; nothing else differs
    assert sorted(S.KERNEL_STATUS_WRITES) == [0x40360, 0x438f4, 0xd0360, 0xd38f4]


def test_kernel_words_read_natively_per_state():
    for name, word in (('m83-probe-kernel-thumb', S.MSR_SPSR_CXSF), ('m83-probe-kernel-arm', S.MSR_SPSR_CF)):
        run = json.loads((S.DEV / 'reports/custom-run' / name / 'run.json').read_text())
        for site, register in S.KERNEL_STATUS_WRITES.items():
            assert struct.unpack('<I', bytes.fromhex(run['peek'][hex(site)]))[0] == word | register, (name, hex(site))


def _ldst(word):
    """(load, size, rn, offset) of an ARM immediate-offset single or halfword transfer, else None."""
    if word >> 28 == 0xf:
        return None
    if word & 0x0e000000 == 0x04000000 and word & (1 << 24):
        off = word & 0xfff
        return bool(word & (1 << 20)), 1 if word & (1 << 22) else 4, (word >> 16) & 15, off if word & (1 << 23) else -off
    if word & 0x0e400090 == 0x00400090 and word & (1 << 24) and word & 0x60:
        off = ((word >> 4) & 0xf0) | (word & 0xf)
        return bool(word & (1 << 20)), 2, (word >> 16) & 15, off if word & (1 << 23) else -off
    return None


def test_noise_reduction_field_is_one_word_at_0x48c():
    im = image()
    expected = {0x900f70: (False, 4, 0x48c), 0x900f1c: (True, 4, 0x48c), 0x108ca84: (True, 4, 0x48c)}
    for site, (load, size, offset) in expected.items():
        got = _ldst(im.u32(site))
        assert got and (got[0], got[1], got[3]) == (load, size, offset), hex(site)
    recorded = {r['at'] for r in json.loads((PROV / 'static/checks.json').read_text())['nr']}
    assert recorded == {hex(a) for a in expected}


def test_drive_root_and_capture_counter():
    im = image()
    assert im.u32(0xb5929c + 4 * 0x77) == 0xa9f944              # menu_tree_roots[0x77]
    assert [im.u32(0xa9f944 + 4 * i) for i in (0, 1, 2)] == [0x77, 7, 0x248]
    # add r1, r1, #0x1680 (0xe2811d5a) and add sl, r7, #0x1680 (0xe287ad5a), each followed by ldrh [that, #0x3c]
    for add, word, load in ((0x11c0fa8, 0xe2811d5a, 0x11c0fac), (0x118cb9c, 0xe287ad5a, 0x118cba0)):
        assert im.u32(add) == word
        got = _ldst(im.u32(load))
        assert got and got[:3] == (True, 2, (word >> 12) & 15) and got[3] == 0x3c


def test_build_matrix_and_mem_review():
    matrix = json.loads((PROV / 'build-matrix/matrix.json').read_text())['configurations']
    sizes = {k: v['image'] for k, v in matrix.items()}
    assert sizes['arm-playback0-base'] == sizes['arm-playback1-base'] == 320700
    assert sizes['thumb-playback0-base'] == 306428 and sizes['arm-playback0-oz'] == 317944
    assert sizes['thumb-playback0-oz'] == 303704
    assert all(v['image'] + v['headroom'] == 327680 for v in matrix.values())
    for name in ('arm-base', 'thumb-base', 'arm-oz', 'thumb-oz'):
        review = json.loads((PROV / f'compiler/mem-{name}.json').read_text())
        assert review['routines']['memcpy']['calls'] == [] and review['routines']['memset']['calls'] == []


def test_smooth_skin_portraits_keep_tone_and_detail():
    data = json.loads((PROV / 'portraits/measure.json').read_text())
    for plane in ('neutral', 'warm', 'cool'):
        for face in map(str, range(6)):
            r = data[plane][face]
            cheek = r['cheek']
            assert cheek['strong']['texture_sd'] < cheek['weak']['texture_sd'] < cheek['off']['texture_sd']
            for k in ('mean_y', 'mean_cb', 'mean_cr'):
                assert abs(cheek['strong'][k] - cheek['off'][k]) < 0.1
            assert r['eye']['strong']['texture_sd'] / r['eye']['off']['texture_sd'] > 0.98
            assert r['clothing']['strong']['texture_sd'] / r['clothing']['off']['texture_sd'] > 0.97


def test_inventory_ledger_and_blockers_move_to_m83_without_class_changes():
    old = json.loads((S.DEV / 'reports/m82-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((PROV / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M83' and new['total'] == 65 and new['counts'] == old['counts'] and new['changes'] == []
    assert [r['name'] for r in new['features']] == [r['name'] for r in old['features']]
    ledger = json.loads((PROV / 'integration_ledger.json').read_text(encoding='utf-8'))
    assert len(ledger['records']) == 81 and ledger['added'] == ['M83-R-01']
    assert ledger['changed'] == ['INV-20', 'INV-23', 'INV-24', 'INV-30', 'INV-32', 'INV-34']
    blockers = {b['id']: b for b in json.loads((S.DEV / 'X100T_BLOCKER_DATABASE.json').read_text(encoding='utf-8'))['blockers']}
    # M85 correction (2026-12-19): the standing database moved to M85, which appends B-27 and B-28 after M83's 26
    # records and removes none (X100T_M85_BLOCKERS.md); M83's 26 are checked by id
    # M86 correction (2026-12-22): M86 appends B-29 and removes none
    # M87 correction (2026-12-23): M87 appends B-30 and B-31 and removes none
    assert len(blockers) == 31 and all('B-%02d' % i in blockers for i in range(1, 27))
    assert blockers['B-26']['status'].startswith('RESOLVED') and blockers['B-01']['status'] == 'OPEN'


def test_resize_outputs_keep_aspect_and_exif():
    rows = {r['run']: r for r in json.loads((PROV / 'resize/measure.json').read_text())}
    assert len(rows) == 36 and rows['m83-rs-s32-640']['output'] == 'missing'   # chose S from S: CANNOT EXECUTE
    for name, r in rows.items():
        if name == 'm83-rs-s32-640':
            continue
        (sw, sh), (ow, oh) = r['source'], r['output']
        assert r['exif'] == r['output'], name
        if (ow, oh) != (768, 280):     # 65:24's 640-class table entry (M81 measured the same)
            assert abs(ow / oh - sw / sh) < 0.02, name


def test_stock_s_sizes_develop_to_l_3_2():
    for r in json.loads((PROV / 'stock-raw/measure-s.json').read_text()):
        assert r['q']['frame'] == r['q']['exif'] == r['r']['frame'] == [4896, 3264]
        assert r['q']['pixels'] == r['r']['pixels'] and r['q_raf_unchanged'] and r['r_raf_unchanged']
        assert r['camera_id'] == 'X100T'


def test_mixed_card_stock_frames_match_stock():
    m = json.loads((PROV / 'playback/mixed2.json').read_text())
    frames = {f['frame']: f for f in m['frames']}
    assert len(frames) == 13 and not any(f['errors'] for f in frames.values()) and m['failures'] == {'G': [], 'A': []}
    assert all(frames[f'DSCF{i:04d}']['identical'] for i in range(1, 6))
    assert not any(frames[f'DSCF{i:04d}']['identical'] for i in range(6, 14))


def test_thumb_image_stores_come_from_thumb_code():
    """reports/m83_tools/thumb_exec.py: the boot-time directory scan and library load, watched from the first instruction.
    In the Thumb image every store comes from a Thumb function (some at PC = 2 mod 4, fetchable only in Thumb state); in
    the ARM image the same functions store the same bytes in ARM state."""
    a = json.loads((PROV / 'thumb/exec/analysis.json').read_text())
    assert a['images']['arm']['sha256'].startswith('c5c5097c') and a['images']['thumb']['sha256'].startswith('0dd055e5')
    arm, thumb = a['runs']['arm'], a['runs']['thumb']
    assert arm['failure'] is None and thumb['failure'] is None
    assert (arm['code_bytes'], thumb['code_bytes']) == (320700, 306428)
    s, t = arm['summary'], thumb['summary']
    assert s['violation'] is None and t['violation'] is None and s['records'] == t['records'] > 0
    assert (s['image_pcs'], s['thumb_pcs'], s['pc_mod4_2'], s['unmapped']) == (13, 0, 0, 0)
    assert (t['image_pcs'], t['arm_pcs'], t['thumb_pcs'], t['unmapped']) == (13, 0, 13, 0) and t['pc_mod4_2'] >= 1
    by_function = lambda run: sorted((w['function'], w['bytes']) for w in run['writes'] if w.get('function'))
    assert by_function(arm) == by_function(thumb) and s['arm_bytes'] == t['thumb_bytes']


def test_m81_resize_set_reruns_match_m81():
    """M81's seven combinations not repeated by the first M83 pass, rerun on the proposed default image: the same output
    size and byte count as M81's file, differing only inside the Exif DateTime string."""
    rows = json.loads((PROV / 'resize/m81-set.json').read_text())['runs']
    assert len(rows) == 7
    for r in rows:
        assert list(r['output']) == list(r['m81_output']) == list(r['exif']), r['run']
        assert r['output_bytes'] == r['m81_bytes'], r['run']
        lo, hi = r['datetime_span']
        assert all(lo <= i < hi for i in r['diff_offsets']), r['run']


def test_protect_blocks_erase_and_unprotect_allows_it():
    runs = {r['run']: r for r in json.loads((PROV / 'playback/protect2.json').read_text())['runs']}
    assert all(r['failure'] is None and r['exit'] == '0' for r in runs.values())
    for r in runs.values():                 # the final card tree holds exactly the files kept, with no data fault
        assert r['card_dcim'] == ['/DCIM/100_FUJI/' + f for f in r['files']] and r['card_data_faults'] == [], r['run']
    assert runs['m83-pb-protect-l32']['files'] == ['DSCF0001.JPG', 'DSCF0001.RAF']      # stock L 3:2: PROTECTED FRAME
    assert runs['m83-pb-unprotect-l32']['files'] == runs['m83-pb-unprotect-l6524']['files'] == []
    # Two frames, DSCF0002 protected: ERASE on it refused twice (pair2); DSCF0001 erased, DSCF0002 refused (pair3)
    assert runs['m83-pb-pair2-l6524']['files'] == ['DSCF0001.JPG', 'DSCF0001.RAF', 'DSCF0002.JPG', 'DSCF0002.RAF']
    assert runs['m83-pb-pair3-l6524']['files'] == ['DSCF0002.JPG', 'DSCF0002.RAF']


MIXED_ADDED = {'mixed4': {'DSCF0004', 'DSCF0008', 'DSCF0009', 'DSCF0010'},      # frames classified by the hooks
               'mixed5': {'DSCF0002', 'DSCF0004', 'DSCF0005', 'DSCF0006'}}


def test_mixed_cards_match_stock_except_added_frames_and_survive_a_power_cycle():
    for key, added in MIXED_ADDED.items():
        m = json.loads((PROV / f'playback/{key}.json').read_text())
        assert m['failures'] == {'G': [], 'A': []} and m['errors'] == {'G': None, 'A': None}, key
        assert m['files_constant'] == {'G': True, 'A': True} and m['power_offs']['G'] and m['power_offs']['A'], key
        assert len(m['medium_changes']['G']) == 1 and m['medium_changes']['G'] == m['medium_changes']['A'], key
        assert [c['card_sha'] for c in m['card_saves']['G']] == [c['card_sha'] for c in m['card_saves']['A']], key
        raw = {f for f, v in m['card'].items() if v['raf']}
        for r in m['saves']:
            if r['view'] == 'menu':
                # RAW CONVERSION is offered for a frame with its RAF; stock greys it for an added size (M80), the hooks
                # offer it. Every other row is the same on both.
                g, a = r['menu_G'], r['menu_A']
                assert g['RAW CONVERSION'] == ('available' if r['frame'] in raw else 'unavailable'), (key, r['frame'])
                assert a['RAW CONVERSION'] == ('available' if r['frame'] in raw - added else 'unavailable'), (key, r['frame'])
                assert {k: v for k, v in g.items() if k != 'RAW CONVERSION'} == {k: v for k, v in a.items() if k != 'RAW CONVERSION'}
                assert r['identical'] == (g == a), (key, r['frame'])
            else:
                assert r['identical'] == (r['frame'] not in added), (key, r['frame'])
            if r['phase'] == 'after':
                assert r['same_as_before_G'] and r['same_as_before_A'], (key, r['frame'])
        assert {r['frame'] for r in m['saves'] if r['phase'] == 'after'} == set(m['card']), key


def test_malformed_identity_and_missing_pairs():
    m = json.loads((PROV / 'playback/malformed2.json').read_text())
    assert m['failures'] == {'G': [], 'A': []} and m['errors'] == {'G': None, 'A': None}
    assert m['files_constant'] == {'G': True, 'A': True} and m['medium_changes'] == {'G': [], 'A': []}
    frames = {(r['frame'], r['view']): r for r in m['saves']}
    assert [k for k, r in frames.items() if not r['identical']] == [('DSCF0004', 'frame')]   # the L 4:3 JPEG's icon
    assert frames['DSCF0001', 'frame']['sha_G'] == frames['DSCF0002', 'frame']['sha_G']     # the same READ ERROR
    assert frames['DSCF0005', 'menu']['menu_G']['RAW CONVERSION'] == 'selected'             # the RAF alone
    assert frames['DSCF0003', 'menu']['menu_G']['RAW CONVERSION'] == 'unavailable'          # another model's JPEG
    assert frames['DSCF0004', 'menu']['menu_G']['RAW CONVERSION'] == 'unavailable'          # its RAF missing
