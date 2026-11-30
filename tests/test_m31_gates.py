# SPDX-License-Identifier: GPL-2.0-or-later
"""M31 host-tier tests: the 24-site flash ledger and its metamorphic hazards, the register audit, scenario facts read
from firmware and emulator source, pointer and ABI negative controls, and recipe-EXIF refinements. No camera."""
import io
import json
import struct
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m31_tools import flash_ledger as L  # noqa: E402

PROV = DEV / 'reports/m31-prov'
BASE = 0x200000


@pytest.fixture(scope='module')
def units():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


@pytest.fixture(scope='module')
def sites():
    calls = json.loads((DEV / 'reports/m29-prov/table_copy.json').read_text())['reader_calls']
    return [(int(c['site'], 16), int(c['callee'], 16)) for c in calls]


def synthetic(words):
    return W.Units([('t', BASE, b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 64)])


# ---------------- Gate 1: flash ledger ----------------
def test_ledger_has_24_mutually_exclusive_sites():
    d = json.loads((PROV / 'flash_ledger.json').read_text())
    assert d['sites'] == 24 == len({r['site'] for r in d['ledger']}) == sum(d['counts'].values())
    assert d['counts'] == {'WRAPPER': 1, 'RUNTIME_UNKNOWN': 11, 'EXACT': 8, 'TABLE_ROWS_DISABLED': 1,
                           'LANGUAGE_BANK': 1, 'FONT_BANK': 1, 'FIXED_OTHER': 1}
    assert all(r['call_chain'][-1] == '0x94cc64' for r in d['ledger'])     # every chain ends at the NAND reader


def test_ledger_rebuild_from_firmware_matches_the_record(units, sites):
    rebuilt = L.build(units.word, sites)
    assert [r['category'] for r in rebuilt] == [r['category'] for r in json.loads((PROV / 'flash_ledger.json').read_text())['ledger']]


@pytest.mark.parametrize('dest', [0x5C0000, 0x4D0000, 0x5E0000])
def test_patched_language_row_into_the_candidate_is_flagged(units, sites, dest):
    patched = {0xaecfb8 + 12 * 9 + 8: dest}
    word = lambda a: patched.get(a, units.word(a))
    row = [r for r in L.build(word, sites) if r['site'] == '0x94e2f4'][0]
    assert row['category'] == 'OVERLAP_RETAINED'


def test_patched_font_map_enabling_a_row_into_the_candidate_is_flagged(units, sites):
    k = units.word(0xaed1d4)                                   # language 0's font row
    r = 0xaed260 + 16 * k
    patched = {r + 8: 0x5A0000, r + 4: 1, r + 12: 1}
    row = [x for x in L.build(lambda a: patched.get(a, units.word(a)), sites) if x['site'] == '0x94e2b4'][0]
    assert row['category'] == 'OVERLAP_RETAINED'


def test_runtime_destination_forced_into_the_candidate_is_flagged():
    """A caller that passes a known destination to an argument-destination loader: the evaluator reads it and the
    effect lands in OVERLAP_RETAINED (the runtime path is caught once its value is known)."""
    from m30_tools.nand_model import arg_at, effect
    words = [0xE3000000, 0xE340005C, 0xEB000000, 0xE12FFF1E, 0xE12FFF1E]   # movw r0,#0 ; movt r0,#0x5c ; bl ; bx lr
    u = synthetic(words)
    v = arg_at(u, W.entry_set(u), BASE + 8, 0)
    assert v == 0x5C0000 and effect(v, 2 * 0x20000)[0] == 'OVERLAP_RETAINED'
    assert effect(v, None)[0] == 'UNKNOWN_LENGTH_MAY_REACH'


@pytest.mark.parametrize('site,dest', [(0x94d3cc, 0x449c4000), (0x94decc, 0xc6c0e0)])
def test_exact_sites_are_in_the_instructions(units, site, dest):
    """The two sites established by reading instructions (M30): r2 comes from a register built with mov/movw + movt."""
    seen = set()
    for a in range(site - 0x40, site, 4):
        i = units.ins(a)
        if i.mnemonic in ('movw', 'mov') and i.operands[1].type == 2:
            lo = i.operands[1].imm
            j = units.ins(a + 4)
            if j.mnemonic == 'movt' and j.operands[0].reg == i.operands[0].reg:
                seen.add((j.operands[1].imm << 16) | (lo & 0xFFFF))
    assert dest in seen


# ---------------- Gate 2: register audit ----------------
def test_register_audit():
    a = json.loads((PROV / 'register_audit.json').read_text())
    assert len(a['rows']) == 15 and all(r['status'] == 'UNKNOWN' for r in a['rows'])
    assert sum(isinstance(r['model_semantics'], dict) for r in a['rows']) == 10
    uploaded = [r for r in a['rows'] if r['writer'] == '0x97e034']
    assert len(uploaded) == 10 and all(r['upload'] for r in uploaded)


def test_decompressor_model_reads_0x3c_as_dimensions():
    lz = Path(r'<PRIVATE_CHECKOUT>\fujimod\crates\emulator-exr2-codecs\src\lz.rs').read_text()
    assert 'self.r(0x3c) as usize & 1023' in lz and '(self.r(0x3c) >> 16) as usize & 1023' in lz
    assert 'self.r(0x20) as u64' in lz and 'self.r(0x48) as u64' in lz      # its address registers are 0x20/0x48 (and 0x10/0x40)


def test_register_loader_is_a_descriptor_driven_copy(units):
    i = units.ins(0x97e034)
    assert (i.mnemonic, i.op_str) == ('str', 'r5, [r4], #4')
    assert units.ins(0x97e014).op_str == 'r4, [r1, #-0xc]'                 # destination register from the descriptor list


def test_candidate_constant_to_mmio_is_flagged():
    """Negative control for the MMIO census: a constant candidate address stored to a register is a hazard."""
    from m28_tools import mmio_census as M
    words = [0xE3001000, 0xE340105C, 0xE3002000, 0xE34F2FF4, 0xE5821000, 0xE12FFF1E]   # r1=0x5c0000 ; r2=0xfff40000 ; str r1,[r2]
    u = synthetic(words)
    _, hazards = M.sweep(u, W.entry_set(u), 't', BASE, u.units[0][2])
    assert hazards and hazards[0]['value'] == '0x5c0000'


def test_dma_write_instrument_positive_control():
    """The RAM watch sees device (DMA) writes: the language bank arrives as model-bus-write records."""
    w = json.loads((DEV / 'reports/m29-prov/watch-memory/watch.json').read_text())
    assert w['memory']['write_bytes']['excluded'] == {'model-bus-write 0x600000': 0x20000, 'model-bus-write 0x620000': 0x20000}


# ---------------- Gate 3: scenario facts ----------------
def test_language_bank_reloads_on_language_change(units):
    from m30_tools.nand_model import callers
    assert [hex(c) for c in callers(units, 0x94e248)] == ['0x919bb8', '0x9dc3c0']
    cmp_, beq = units.ins(0x919bb0), units.ins(0x919bb4)
    assert cmp_.mnemonic == 'cmp' and beq.mnemonic == 'beq'                 # skip only when the language is unchanged


def test_movie_refusal_is_the_warp_model():
    warp = (DEV / 'fork/fujimod/crates/emulator-exr2-isp-output/src/warp.rs').read_text()
    assert 'warp geometry exceeds packed422 endpoint law' in warp
    s = json.loads((DEV / 'reports/m30-prov/scenarios/scenarios.json').read_text())
    assert s['refused']['stage'] == 'movie' and 'packed422' in s['refused']['error']


# ---------------- Gates 4-5: pointer and ABI negatives ----------------
def test_value_of_the_bounded_site_used_as_an_address_is_an_overlap():
    v = int([r for r in json.loads((DEV / 'reports/m30-prov/values_46.json').read_text())['rows'] if r['addr'] == '0x1da5478'][0]['value'], 16)
    assert 0x4D0000 <= v < 0x600000
    words = [0xE3001000 | ((v >> 12) & 0xF) << 16 | (v & 0xFFF), 0xE3401000 | ((v >> 28) & 0xF) << 16 | ((v >> 16) & 0xFFF),
             0xE5910000, 0xE12FFF1E]                                         # r1 = value ; ldr r0,[r1]
    u = synthetic(words)
    assert W.check(u, W.entry_set(u), BASE + 8)[0] == 'VERIFIED_OVERLAP'


def test_stack_slot_escape_without_overwrite_stays_unresolved():
    """0x10BB480 shape without the overwrite: the candidate value stays in the slot whose address is passed on."""
    from m25_tools import pointer_scope as PS
    from m25_tools.exec_units import Unit
    from m26_tools import pointer_scope_ip as IP
    words = [0xE3033A41, 0xE340305C,                          # movw r3,#0x3a41 ; movt r3,#0x5c  (0x5c3a41)
             0xE50B3010, 0xE24B0010, 0xEB000000, 0xE12FFF1E, 0xE12FFF1E]   # str r3,[fp,#-0x10] ; sub r0,fp,#0x10 ; bl ; bx
    data = b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 32
    from capstone import arm as A
    cls = IP.analyse_site(PS.Image([Unit('t', BASE, data, True, 'test')]), BASE + 4, A.ARM_REG_R3)[0]
    assert cls == 'UNRESOLVED'


def test_tail_call_into_a_clobbering_function_fails_the_audit():
    from m28_tools.callee_save import Auditor
    words = [0xEA000002, 0, 0, 0, 0xE3A04001, 0xE12FFF1E]     # b +0x10 -> mov r4,#1 ; bx lr
    ok, why = Auditor(synthetic(words)).check(BASE)
    assert not ok and 'writes r4' in why


# ---------------- Gate 6: recipe EXIF refinements ----------------
SHOT = DEV / 'reports/custom-run/m29-hb-cc-c4/DSCF0001.JPG'


def _ifd1_thumbnail(data):
    """IFD1's JPEG thumbnail, parsed from the TIFF structure (IFD0's next pointer -> 0x201 offset, 0x202 length)."""
    from x100t_dev import recipe_exif as X
    at, length = X._app1(data)
    t = data[at + 10:at + 2 + length]
    e = '<' if t[:2] == b'II' else '>'
    ifd0 = struct.unpack(e + 'I', t[4:8])[0]
    n0 = struct.unpack(e + 'H', t[ifd0:ifd0 + 2])[0]
    ifd1 = struct.unpack(e + 'I', t[ifd0 + 2 + 12 * n0: ifd0 + 6 + 12 * n0])[0]
    tags = {tag: struct.unpack(e + 'I', value)[0] for tag, _, _, value in X._ifd_entries(t, e, ifd1)[1]}
    return t[tags[0x201]: tags[0x201] + tags[0x202]]


def test_thumbnail_and_makernote_survive():
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = SHOT.read_bytes()
    out = X.tag_shot(data, E.Recipe(name='C4', film_simulation='Classic Chrome'))
    t0, t1 = _ifd1_thumbnail(data), _ifd1_thumbnail(out)
    assert t0[:2] == b'\xff\xd8' and t0 == t1                               # the thumbnail is still found and identical
    mk = lambda d: Image.open(io.BytesIO(d)).getexif().get_ifd(0x8769)[0x927C]
    assert mk(data) == mk(out)


def test_idempotent_same_recipe_and_refusal_of_another():
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = SHOT.read_bytes()
    r = E.Recipe(name='Kodachrome-ish', film_simulation='Classic Chrome', dynamic_range='DR400', iso=3200)
    once = X.tag_shot(data, r)
    assert X.tag_shot(once, r) is once                                       # second run is a no-op
    with pytest.raises(X.ExifError, match='already present'):
        X.tag_shot(once, E.Recipe(name='other'))
    assert X.description(data) is None and X.description(once).startswith('FM:Kodachrom')


def test_fixed_fields_one_character_too_long_are_refused():
    from x100t_dev import recipe_editor as E, recipe_exif as X
    r = E.Recipe(name='x', film_simulation='Classic Chrome', iso=3200)
    fixed = len(X.summary(r)) - 1                               # 'FM:' + 'x' + rest; the name may not shrink below 1
    assert X.summary(r, limit=fixed + 1) == X.summary(r)
    with pytest.raises(X.ExifError, match='does not fit'):
        X.summary(r, limit=fixed)


def test_page_clearing_restores_the_original_settings_exactly(tmp_path):
    from x100t_dev.hide_films_page import HideFilmsPage
    base = json.loads((DEV / 'reports/native-recipes/base1.json').read_text())
    for path, text in base.items():
        f = tmp_path / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    page = HideFilmsPage(tmp_path)
    page.set_hidden(13, True)
    page.set_hidden(200, True)
    page.save()
    page = HideFilmsPage(tmp_path)
    page.set_hidden(13, False)
    page.set_hidden(200, False)
    page.save()
    data = json.loads((tmp_path / 'FUJIMOD/SETTINGS.JSN').read_text())
    assert data == dict(json.loads(base['FUJIMOD/SETTINGS.JSN']), films={'hidden': []})


def test_harness_main_shadows_no_module_function():
    """M31 regression guard: a local named like a module function (it was `state`) breaks every still_effects run, and
    recorded-run replay tests cannot notice. Checked statically."""
    import ast
    tree = ast.parse((DEV / 'src/x100t_dev/still_effects.py').read_text())
    main = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main'][0]
    functions = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    stored = {n.id for n in ast.walk(main) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    assert stored & functions == set()


def test_m31_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m30-prov/fujimod_tracker_m30.json').read_text())
    b = json.loads((PROV / 'fujimod_tracker_m31.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m31']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4}
