# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 adversarial controls (HOST SYNTHETIC + recorded M26 records). No camera.

Oracle v2 (coprocessor classes, VLDR offset soundness, VFP DB/IA layout, generic LDC unknown footprint, PC-based
blocks), transfer v2 (writeback, load destinations, conditional join, multi-destination, stated AAPCS assumption),
CFG v2 (no fall-through after an unconditional return), the interprocedural explorer's conditional-kill rule and
callee following, the paired recount records, provenance guards and M25 record immutability."""
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m19_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import capstone
from capstone import arm as A
import interval_domain as D
from m19_effective_address import Analyzer
from m21_tools.effect_census import REG, oracle_effects, eval_effect
from m26_tools import oracle_v2 as V
from m26_tools.transfer_v2 import transfer_v2, ASSUMPTION
from m26_tools import paired_recount as PR
from m26_tools import pointer_scope_ip as IP
from m25_tools import pointer_scope as PS
from m25_tools.exec_units import Unit

PROV = DEV / 'reports/m26-prov'
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
R = {i: getattr(A, 'ARM_REG_R%d' % i) for i in range(13)}


def movw(rd, imm): return 0xE3000000 | (rd << 12) | (imm & 0xFFF) | ((imm & 0xF000) << 4)
def movt(rd, imm): return 0xE3400000 | (rd << 12) | (imm & 0xFFF) | ((imm & 0xF000) << 4)


def v2(word, addr=0x1000, regs=None):
    st, efs, form = V.decode(word, addr)
    return st, [V.evaluate(e, regs or {}, REG)[0] for e in efs], efs


# ---------------- oracle v2 ----------------
@pytest.mark.parametrize('word', [0xEC410F02, 0xEC510F02, 0xEC410B10, 0xEC010F02, 0xFC510F02])
def test_register_only_and_undefined_coprocessor_words_are_not_memory(word):
    assert V.decode(word, 0x1000)[0] == 'non_memory'


def test_vldr_offset_footprint_soundness_v1_vs_v2():
    """vldr d0,[r1,#16] with r1=0x4cfff0 reads 0x4d0000..0x4d0007: v1 modeled 16 bytes at r1 (NO_OVERLAP)."""
    word = 0xED910B04
    efs, _ = oracle_effects(word, 0x1000, expand=True)
    v1 = {eval_effect(ef, {R[1]: D.exact(0x4CFFF0)})[0] for ef in efs}
    assert v1 == {'NO_OVERLAP'}                                       # the v1 defect, pinned
    st, cls, e = v2(word, regs={R[1]: D.exact(0x4CFFF0)})
    assert st == 'memory' and cls == ['OVERLAP'] and e[0].width == 8 and e[0].imm == 16


def test_vldr_negative_offset():
    st, cls, e = v2(0xED110A02, regs={R[1]: D.exact(0x640008)})      # vldr s0,[r1,#-8] -> 0x640000
    assert cls == ['NO_OVERLAP'] and e[0].imm == -8 and e[0].width == 4


def test_vpush_layout_is_decrement_before():
    st, cls, e = v2(0xED2D8B04, regs={A.ARM_REG_SP: D.exact(0x4D0010)})   # vpush {d8,d9}: 16 bytes below sp
    assert len(e) == 4 and e[0].imm == -16 and set(cls) == {'OVERLAP'}


def test_generic_ldc_footprint_unknown():
    st, cls, e = v2(0xED910504, regs={R[1]: D.exact(0x100000)})
    assert cls == ['UNKNOWN'] and e[0].unknown_footprint


def test_pc_based_block_exact_and_edge():
    st, cls, e = v2(0xE91F000F, addr=0x640000)                        # ldmdb pc,{r0-r3} at 0x640000
    assert st == 'memory' and cls == ['OVERLAP', 'OVERLAP', 'NO_OVERLAP', 'NO_OVERLAP']
    st, cls, _ = v2(0xE89F0003, addr=0x1000)
    assert cls == ['NO_OVERLAP', 'NO_OVERLAP']


def test_pc_literal_still_excluded():
    assert V.decode(0xE59F0004, 0x1000)[0] == 'excluded_pc'


# ---------------- transfer v2 ----------------
class _NoImage:
    regions = []


def _run(words, init, which='v2'):
    az = Analyzer(_NoImage())
    regs = dict(init)
    for k, w in enumerate(words):
        i = next(MD.disasm(struct.pack('<I', w), 0x200000 + 4 * k))
        transfer_v2(az, i, regs) if which == 'v2' else az.transfer(i, regs)
    return regs


@pytest.mark.parametrize('name,words,init,reg,v1,v2_', [
    ('pre-index writeback', [0xE5F1C001], {1: 0xB48318}, 1, ('exact', 0xB48318), ('exact', 0xB48319)),
    ('post-index writeback', [0xE4910004], {1: 0x100000}, 1, ('exact', 0x100000), ('exact', 0x100004)),
    ('ldrb destination', [0xE5D03000], {3: 5}, 3, ('exact', 5), ('top',)),
    ('conditional write joins', [0x13001010], {1: 7}, 1, ('exact', 16), ('ival', 7, 16)),
    ('ldm loads every listed register', [0xE8B00006], {0: 0x100000, 1: 1}, 1, ('exact', 1), ('top',)),
    ('ldm writeback', [0xE8B00006], {0: 0x100000}, 0, ('top',), ('exact', 0x100008)),
    ('pop restores every register', [0xE8BD0070], {5: 9}, 5, ('exact', 9), ('top',)),
    ('umull second destination', [0xE0810392], {1: 3}, 1, ('exact', 3), ('top',)),
])
def test_transfer_v1_defects_and_v2_fixes(name, words, init, reg, v1, v2_):
    init = {R[k]: D.exact(v) for k, v in init.items()}
    assert _run(words, init, 'v1').get(R[reg]) == v1, 'v1 behaviour (the defect) changed'
    assert _run(words, init, 'v2').get(R[reg]) == v2_


def test_call_assumption_is_explicit():
    regs = _run([0xEB000000], {R[4]: D.exact(0x1234), R[0]: D.exact(1)})
    assert regs[R[4]] == D.exact(0x1234) and regs[R[0]] == D.TOP
    assert 'AAPCS' in ASSUMPTION and 'r4-r11' in ASSUMPTION


def test_writeback_loop_widens_instead_of_freezing():
    """A byte-scan loop must not keep its base exact (the 0x9B2560 lesson)."""
    words = [movw(1, 0x8318), movt(1, 0xB4), 0xE5F1C001, 0xE35C0000, 0x1AFFFFFC, 0xE12FFF1E]   # ldrb ip,[r1,#1]!; cmp; bne back
    insns = [next(MD.disasm(struct.pack('<I', w), 0x200000 + 4 * k)) for k, w in enumerate(words)]
    az = Analyzer(_NoImage())
    for la, body, st0 in PR.cfg_blocks_v2(insns, az, transfer_v2):
        regs = dict(st0)
        for i in body:
            if i.address == 0x200008:
                assert regs.get(R[1]) != D.exact(0xB48318)
            transfer_v2(az, i, regs)


# ---------------- CFG v2 ----------------
def _blocks(words, fn):
    insns = [next(MD.disasm(struct.pack('<I', w), 0x200000 + 4 * k)) for k, w in enumerate(words)]
    return {la: st for la, _, st in fn(insns, Analyzer(_NoImage()))}, insns


def test_no_fall_through_after_unconditional_pop_pc():
    words = [0xE3A01001, 0xE8BD8000, 0xE5910000, 0xE12FFF1E]    # mov r1,#1 ; pop {pc} ; ldr r0,[r1] ; bx lr
    v1, _ = _blocks(words, lambda i, az: PR.cfg_blocks(i, az))
    v2b, _ = _blocks(words, lambda i, az: PR.cfg_blocks_v2(i, az, transfer_v2))
    assert 0x200008 in v2b and v2b[0x200008].get(R[1], D.TOP) == D.TOP     # unreachable: nothing flows in
    assert 0x200008 not in v1                                              # v1: same block, r1 flows through


def test_conditional_pop_keeps_fall_through():
    words = [0xE3A01001, 0x08BD8000, 0xE5910000, 0xE12FFF1E]    # popeq {pc}
    v2b, _ = _blocks(words, lambda i, az: PR.cfg_blocks_v2(i, az, transfer_v2))
    assert v2b[0x200008].get(R[1]) is not None and v2b[0x200008].get(R[1]) != D.TOP


# ---------------- interprocedural explorer ----------------
def _site(words, reg=A.ARM_REG_R3):
    data = b''.join(w.to_bytes(4, 'little') for w in words) + b'\x00' * 32
    return IP.analyse_site(PS.Image([Unit('t', 0x200000, data, True, 'test')]), 0x200004, reg)[0]


HEAD = [movw(3, 0xB3D6), movt(3, 0x5D)]
CMP_R2_R3, MOVGT_R3_0, STRGT_R3, MOVLE_R2_1, STRLE_R2 = 0xE1520003, 0xC3A03000, 0xC58D3010, 0xD3A02001, 0xD58D2010
LDR_R2_SLOT, LDR_IDX, CMP_R0_R1, STRGE_R3, MOVLE_R3_5 = 0xE59D2010, 0xE791B102, 0xE1500001, 0xA58D3010, 0xD3A03005
LDR_R0_R3, BX = 0xE5930000, 0xE12FFF1E


@pytest.mark.parametrize('name,words,expect', [
    ('0xBD6C48 shape: same-condition kill', HEAD + [CMP_R2_R3, MOVGT_R3_0, STRGT_R3, MOVLE_R2_1, STRLE_R2, LDR_R2_SLOT, LDR_IDX, BX], 'PROVEN_NON_POINTER_INTERPROCEDURAL'),
    ('flag change between kill and use', HEAD + [CMP_R2_R3, MOVGT_R3_0, CMP_R0_R1, STRGT_R3, LDR_R2_SLOT, LDR_IDX, BX], 'CANDIDATE_POINTER_DEREFERENCED'),
    ('different condition', HEAD + [CMP_R2_R3, MOVGT_R3_0, STRGE_R3, LDR_R2_SLOT, LDR_IDX, BX], 'CANDIDATE_POINTER_DEREFERENCED'),
    ('complement kill', HEAD + [CMP_R2_R3, MOVGT_R3_0, MOVLE_R3_5, LDR_R0_R3, BX], 'PROVEN_NON_POINTER_INTERPROCEDURAL'),
    ('complement split by cmp', HEAD + [CMP_R2_R3, MOVGT_R3_0, CMP_R0_R1, MOVLE_R3_5, LDR_R0_R3, BX], 'CANDIDATE_POINTER_DEREFERENCED'),
    ('no kill (control)', HEAD + [CMP_R2_R3, LDR_R0_R3, BX], 'CANDIDATE_POINTER_DEREFERENCED'),
])
def test_conditional_kill_rule(name, words, expect):
    assert _site(words) == expect


def test_callee_dereference_is_detected():
    # caller: r0 = 0x4d0000 ; bl callee ; bx lr      callee (at +0x10): ldr r1,[r0] ; bx lr
    words = [movw(0, 0), movt(0, 0x4D), 0xEB000000, BX, 0xE5901000, BX]   # bl +0 -> 0x200010
    data = b''.join(w.to_bytes(4, 'little') for w in words) + b'\x00' * 32
    img = PS.Image([Unit('t', 0x200000, data, True, 'test')])
    assert IP.analyse_site(img, 0x200004, A.ARM_REG_R0)[0] == 'CANDIDATE_POINTER_DEREFERENCED'


def test_stack_slot_round_trip_is_followed():
    # r3 = candidate ; str r3,[sp,#4] ; mov r3,#0 ; ldr r2,[sp,#4] ; ldr r0,[r2] ; bx lr
    words = [movw(3, 0), movt(3, 0x4D), 0xE58D3004, 0xE3A03000, 0xE59D2004, 0xE5920000, BX]
    assert _site(words) == 'CANDIDATE_POINTER_DEREFERENCED'


def test_global_store_stays_unresolved():
    words = HEAD + [movw(1, 0x1000), movt(1, 0x20), 0xE5813000, 0xE3A03000, BX]    # str r3,[r1]
    assert _site(words) == 'UNRESOLVED'


# ---------------- records ----------------
def test_pointer_ip_records():
    s = json.loads((PROV / 'pointer_scope_ip_summary.json').read_text())
    assert s['sites'] == 160 and s['by_class'].get('CANDIDATE_POINTER_DEREFERENCED', 0) == 0
    assert s['by_class']['PROVEN_NON_POINTER_INTERPROCEDURAL'] + s['by_class']['UNRESOLVED'] == 160
    pre = json.loads((PROV / 'pre-refinement/pointer_scope_ip_summary.json').read_text())
    assert pre['by_class'].get('CANDIDATE_POINTER_DEREFERENCED') == 1     # the investigated false alarm, kept


def test_attempt1_invalidated_and_preserved():
    assert (PROV / 'recount-attempt1-invalidated/INVALIDATED.md').exists()
    a1 = json.loads((PROV / 'recount-attempt1-invalidated/recount_summary.json').read_text())
    assert a1['populations']['main']['v1']['sites'] == 645926


def test_effect_records_cli_refuses_to_overwrite(tmp_path):
    for n in ('effect_records_summary.json',):
        (tmp_path / n).write_text('{}')
    done = subprocess.run([sys.executable, str(DEV / 'reports/m22_tools/effect_records.py'), '--out-dir', str(tmp_path)],
                          cwd=DEV, capture_output=True, text=True, timeout=120)
    assert done.returncode != 0 and 'refusing to overwrite' in (done.stderr + done.stdout)


def test_m25_records_unchanged():
    bad = []
    for line in (DEV / 'records/m25-end/sources.sha256').read_text().splitlines():
        h, p = line.split(' *', 1)
        p = p[2:] if p.startswith('./') else p
        if p.startswith(('reports/m25-prov', 'reports/m25_tools', 'X100T_M25_')):
            if hashlib.sha256((DEV / p).read_bytes()).hexdigest() != h:
                bad.append(p)
    assert bad == []


# ---------------- corrected recount records (attempt 2) ----------------
def _recount():
    return json.loads((PROV / 'recount_summary.json').read_text())['populations']


def test_v1_control_reproduces_recorded_censuses_exactly():
    p = _recount()
    m, b = p['main']['v1'], p['boot_overlays']['v1']
    assert (m['sites'], m['effects']) == (645926, 4966142)
    assert m['site_classes'] == {'UNKNOWN': 559864, 'NO_OVERLAP': 86059, 'MAY_OVERLAP': 3}
    assert m['effect_classes'] == {'UNKNOWN': 4877595, 'NO_OVERLAP': 88544, 'MAY_OVERLAP': 3}
    assert (b['sites'], b['effects']) == (559940, 1641998)          # M25's report said 1,643,998 (arithmetic error)


def test_v2_population_conservation():
    p = _recount()
    for pop, removed in (('main', 21130), ('boot_overlays', 1258)):
        t = p[pop]['transitions']
        assert p[pop]['v2']['sites'] == p[pop]['v1']['sites'] - removed
        assert sum(v for k, v in t.items() if k.endswith('->NOT_A_SITE')) == removed
        assert not any(k.startswith('NOT_A_SITE->') for k in t)          # v2 adds no site v1 lacked
        assert sum(t.values()) == p[pop]['v1']['sites']
        assert sum(p[pop]['v2']['site_classes'].values()) == p[pop]['v2']['sites']
        assert sum(p[pop]['v2']['effect_classes'].values()) == p[pop]['v2']['effects']


def test_v2_no_definite_and_no_may_promoted_to_safe():
    p = _recount()
    for pop in p.values():
        assert pop['definite_v2'] == [] and pop['may_v2'] == []
        assert not any(k.startswith('MAY_OVERLAP->NO_OVERLAP') for k in pop['transitions'])


def test_recount_attribution_conserves_effects():
    a = json.loads((PROV / 'recount_attribution.json').read_text())
    p = _recount()
    for pop in ('main', 'boot_overlays'):
        assert a[pop]['effect_delta_total'] == p[pop]['v1']['effects'] - p[pop]['v2']['effects']
    assert a['main']['transition_causes']['UNKNOWN->NO_OVERLAP']['oracle_v2_pc_block_exact'] == 2358


def test_populations_are_address_disjoint():
    import itertools
    from x100t_dev import stock_image
    from m25_tools.exec_units import load_units
    img = stock_image.load('x100t-111')
    spans = [(r.address, r.address + len(r.data)) for r in img.regions if r.role in ('resident', 'resident-module', 'kernel')]
    spans += [(u.address, u.address + len(u.data)) for u in load_units() if u.name in ('boot', 'overlay48', 'overlay4a', 'overlay4b')]
    for (a0, a1), (b0, b1) in itertools.combinations(spans, 2):
        assert a1 <= b0 or b1 <= a0, (hex(a0), hex(b0))


def test_former_may_watchlist_keeps_all_four():
    w = json.loads((PROV / 'former_may_watchlist.json').read_text())
    assert {s['pc'] for s in w['sites']} == {'0x9b2560', '0xbc860c', '0x10aa438', '0x1d0e158'}
    assert all(s['v2'] == 'UNKNOWN' for s in w['sites'])


# ---------------- memory review ----------------
def test_dma_descriptor_pointer_field_stays_unknown():
    """A destination pointer read out of a descriptor in memory is TOP, so a store through it is UNKNOWN."""
    words = [movw(0, 0x2000), movt(0, 0xFFF4), 0xE5901008, 0xE5813000]   # r0=0xfff42000 ; ldr r1,[r0,#8] ; str r3,[r1]
    regs = _run(words[:3], {})
    assert regs.get(R[1], D.TOP) == D.TOP
    st, cls, _ = v2(0xE5813000, regs=regs)
    assert cls == ['UNKNOWN']


# ---------------- recipe-exif prototype ----------------
def test_recipe_exif_summary_prototype():
    from x100t_dev import recipe_editor as E
    r = E.Recipe(name='Kodachrome-ish', film_simulation='Classic Chrome', dynamic_range='DR400', white_balance='Kelvin',
                 wb_kelvin=5600, white_balance_red=2, white_balance_blue=-3, highlight=-1, shadow=2, iso=3200)
    s = r.exif_summary()
    assert s == 'Kodachrome-ish: Classic Chrome | DR400 | WB 5600K R+2 B-3 | H-1 S+2 C+0 Sh+0 NR+0 | ISO3200'
    assert len(E.Recipe(name='N' * 63, description='x').exif_summary()) <= 255
    with pytest.raises(E.RecipeError):
        E.Recipe(name='bad', highlight=9).exif_summary()


def test_slot_address_escape_through_writeback_is_caught():
    """The 0x10BB480 shape: the slot's address is formed with sub and moved by store writeback, then passed."""
    words = [movw(3, 0x3A41), movt(3, 0x5C),        # r3 = 0x5c3a41
             0xE50B3010,                              # str r3,[fp,#-0x10]
             0xE3A03000,                              # mov r3,#0
             0xE24B200C,                              # sub r2,fp,#0xc
             0xE5623004,                              # strb r3,[r2,#-4]!   (r2 -> fp-0x10)
             0xEB000000,                              # bl next (r2 = slot address)
             BX, BX]
    assert _site(words) == 'UNRESOLVED'


R3_CANDIDATE = [movw(3, 0x3A41), movt(3, 0x5C)]
STR_R3_SP8, MOV_R3_0, LDR_R1_R0 = 0xE58D3008, 0xE3A03000, 0xE5901000


@pytest.mark.parametrize('name,body,expect', [
    # The 0x1DA6F8C shape: pushing a tainted register must not taint sp, so fp = sp+4 stays clean.
    ('push does not taint sp', [0xE1A01003, 0xE92D000E, 0xE92D4800, 0xE28DB004, 0xE50B0014, BX], 'UNRESOLVED'),
    ('load through a frame-derived register', [STR_R3_SP8, MOV_R3_0, 0xE28D2008, 0xE5920000, LDR_R1_R0, BX],
     'CANDIDATE_POINTER_DEREFERENCED'),
    ('sp slot shifts with push', [STR_R3_SP8, MOV_R3_0, 0xE92D0030, 0xE59D0010, LDR_R1_R0, BX],
     'CANDIDATE_POINTER_DEREFERENCED'),
    ('shifted slot no longer at the old offset', [STR_R3_SP8, MOV_R3_0, 0xE92D0030, 0xE59D0008, LDR_R1_R0, BX],
     'PROVEN_NON_POINTER_INTERPROCEDURAL'),
    ('unknown sp change with a tainted sp slot', [STR_R3_SP8, MOV_R3_0, 0xE04DD002, BX], 'UNRESOLVED'),
    ('strd second register', [0xE3A02000, 0xE1C020F0, MOV_R3_0, BX], 'UNRESOLVED'),
    ('vstr of a tainted value', [0xEE003A10, 0xED800A00, MOV_R3_0, BX], 'UNRESOLVED'),
    ('byte store does not kill a slot', [STR_R3_SP8, MOV_R3_0, 0xE5CD3008, 0xE59D0008, LDR_R1_R0, BX],
     'CANDIDATE_POINTER_DEREFERENCED'),
])
def test_frame_and_store_soundness(name, body, expect):
    assert _site(R3_CANDIDATE + body) == expect, name


def test_adjacent_slot_is_not_a_hit_but_overlap_is():
    """A word load hits only slots that share a byte with it (the 0x1E1C8A0 shape: slots at -0x14, load at -0x18)."""
    store_m14 = 0xE50B3014                                   # str r3,[fp,#-0x14]
    assert _site(R3_CANDIDATE + [store_m14, MOV_R3_0, 0xE51B0018, LDR_R1_R0, BX]) == 'PROVEN_NON_POINTER_INTERPROCEDURAL'
    assert _site(R3_CANDIDATE + [store_m14, MOV_R3_0, 0xE51B0016, LDR_R1_R0, BX]) == 'CANDIDATE_POINTER_DEREFERENCED'
    assert _site(R3_CANDIDATE + [store_m14, MOV_R3_0, 0xE14B01D8, LDR_R1_R0, BX]) == 'CANDIDATE_POINTER_DEREFERENCED'


def test_slots_are_byte_granular():
    """The 0x1DA64EC shape: a tainted byte at fp-0x11 does not taint the word at fp-0x10; a byte store clears one byte."""
    strb_m11, ldr_m10, ldrb_m11 = 0xE54B3011, 0xE51B0010, 0xE55B0011
    assert _site(R3_CANDIDATE + [strb_m11, MOV_R3_0, ldr_m10, LDR_R1_R0, BX]) == 'PROVEN_NON_POINTER_INTERPROCEDURAL'
    assert _site(R3_CANDIDATE + [strb_m11, MOV_R3_0, ldrb_m11, LDR_R1_R0, BX]) == 'CANDIDATE_POINTER_DEREFERENCED'
    word_m14, strb_m13, ldr_m14 = 0xE50B3014, 0xE54B3013, 0xE51B0014
    # word stored, then one byte overwritten: three tainted bytes remain
    assert _site(R3_CANDIDATE + [word_m14, MOV_R3_0, strb_m13, ldr_m14, LDR_R1_R0, BX]) == 'CANDIDATE_POINTER_DEREFERENCED'
    # word stored, then the whole word overwritten
    assert _site(R3_CANDIDATE + [word_m14, MOV_R3_0, word_m14, ldr_m14, LDR_R1_R0, BX]) == 'PROVEN_NON_POINTER_INTERPROCEDURAL'


def test_pointer_ip_final_records_after_soundness_fixes():
    rows = {json.loads(l)['addr']: json.loads(l) for l in open(PROV / 'pointer_scope_ip_sites.jsonl')}
    assert rows['0x10bb480']['m26_class'] == 'UNRESOLVED' and rows['0x10bb480']['events'].get('ADDRESS_ESCAPE')
    old = {json.loads(l)['addr']: json.loads(l) for l in open(PROV / 'pre-frame-fix/pointer_scope_ip_sites.jsonl')}
    # the soundness fixes only withdraw proofs; none is newly granted
    assert not [a for a in rows if old[a]['m26_class'] != 'PROVEN_NON_POINTER_INTERPROCEDURAL'
                and rows[a]['m26_class'] == 'PROVEN_NON_POINTER_INTERPROCEDURAL']
    for d in ('pre-frame-fix', 'intermediate-escape-only', 'intermediate-word-slots'):
        assert (PROV / d / 'pointer_scope_ip_summary.json').exists()


@pytest.mark.parametrize('dr,iso,warned', [
    ('DR100', None, False), ('DR200', 400, False), ('DR200', 3200, False), ('DR400', 800, False), ('DR400', 1600, False),
    ('DR200', None, True), ('DR200', 200, True), ('DR200', 320, True), ('DR400', None, True), ('DR400', 500, True),
    ('DR400', 640, True), ('DR-Auto', None, False),
])
def test_editor_warns_where_stock_refuses_dr(dr, iso, warned):
    from x100t_dev import recipe_editor as E
    r = E.Recipe(name='W', dynamic_range=dr, iso=iso)
    r.validate()                                       # warnings never make a recipe invalid
    assert bool(r.stock_rule_warnings()) == warned


def test_unknown_to_no_upgrades_are_split_and_analyzer_ones_held():
    w = json.loads((PROV / 'unk_to_no_pending_witness.json').read_text())['populations']
    assert (w['main']['pc_block_exact_kept'], w['main']['pending_witness']) == (2358, 825)
    assert (w['boot_overlays']['pc_block_exact_kept'], w['boot_overlays']['pending_witness']) == (306, 203)
    assert len(set(w['main']['pending_addrs'])) == 825


def test_m26_tracker_changes_no_status_and_adds_no_verified_offline():
    a = json.loads((DEV / 'reports/m25-prov/fujimod_tracker_m25.json').read_text())
    b = json.loads((PROV / 'fujimod_tracker_m26.json').read_text())
    sa = {r['stable_id']: r['status'] for r in a['records']}
    sb = {r['stable_id']: r['status'] for r in b['records']}
    assert sa == sb and b['m26_status_changes'] == 0
    notes = {r['original_text']: r['note'] for r in b['records'] if r['category'] == 'fujimod_feature'}
    for stub in ('recipe-exif', 'hide-films', 'menu-order'):
        assert 'NOT_IMPLEMENTED' in notes[stub]
