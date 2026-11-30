# SPDX-License-Identifier: GPL-2.0-or-later
"""M30 host-tier tests: NAND reader model, the 46 candidate values, ABI negative controls, recipe EXIF and the HIDE
FILMS page model. Emulator JPEGs are read from recorded runs. No camera."""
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
from m29_tools import regions as R  # noqa: E402
from m30_tools import nand_model as N  # noqa: E402

PROV = DEV / 'reports/m30-prov'


@pytest.fixture(scope='module')
def units():
    from m25_tools.exec_units import load_units
    from m27_tools import witness_independent as W
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


# ---------------- Gate 1: NAND reader model ----------------
def test_nand_model_records():
    s = json.loads((PROV / 'nand_model.json').read_text())['summary']
    assert s['overlap_retained'] == []
    assert s['by_region'] == {'STOCK_COVERED_HAZARD': 35, 'OUTSIDE': 11, 'UNKNOWN': 14, 'OUTSIDE_ABOVE_CANDIDATE': 3, 'NO_OWN_EFFECT': 1}
    assert s['by_kind'] == {'TABLE': 45, 'ARG': 13, 'OBJECT': 3, 'WRAPPER': 1, 'EXACT': 2}


@pytest.mark.parametrize('fn,bound,table', [(0x94e35c, 6, 0xaed180), (0x94e444, 2, 0xaecf94), (0x94e248, 0x22, None)])
def test_table_loader_bounds_are_in_firmware(units, fn, bound, table):
    """Each modeled table loader refuses an index above its bound with cmp r0,#bound, and names its table."""
    seen_cmp = seen_table = False
    for a in range(fn, fn + 0x40, 4):
        i = units.ins(a)
        if i.mnemonic == 'cmp' and i.operands[1].type == 2 and i.operands[1].imm == bound:
            seen_cmp = True
        if table and i.mnemonic == 'movw' and i.operands[1].imm == table & 0xFFFF and units.ins(a + 4).operands[1].imm == table >> 16:
            seen_table = True
    assert seen_cmp and (seen_table or table is None)


def test_font_loader_rows_stay_outside_the_candidate(units):
    rows = [(units.word(0xaed180 + 12 * i + 4), units.word(0xaed180 + 12 * i + 8)) for i in range(7)]
    assert {d for _, d in rows} == {0x6e0000}
    assert max(d + b * N.BLOCK for b, d in rows) == 0x840000                  # a private upstream change font bank 0x6e0000..0x840000


@pytest.mark.parametrize('dest,length,expect', [
    (0x449c4000, None, 'OUTSIDE_ABOVE_CANDIDATE'),     # alias of 0x9c4000, ascending: cannot reach the candidate
    (0x600000, None, 'STOCK_COVERED_HAZARD'),
    (0x5ff000, None, 'UNKNOWN_LENGTH_MAY_REACH'),
    (0x400000, None, 'UNKNOWN_LENGTH_MAY_REACH'),       # below: an unknown length may reach it
    (0x400000, 0xd0000, 'OUTSIDE'), (0x400000, 0xd0004, 'OVERLAP_RETAINED'),
    (0x405f0000, 0x20000, 'OVERLAP_RETAINED'),         # the DMA alias of a candidate address
])
def test_effect_classification(dest, length, expect):
    assert N.effect(dest, length)[0] == expect


# ---------------- Gate 5: the 46 values ----------------
def test_values_46_table():
    t = json.loads((PROV / 'values_46.json').read_text())
    s = t['summary']
    assert (s['total'], s['active'], s['excluded']) == (83, 46, 37)
    assert s['dereferenced'] == [] and s['proven_now'] == ['0x1da5478']
    assert s['statuses'] == {'UNKNOWN': 44, 'UNSAFE_ESCAPE': 1, 'EXCLUDED_REGION_VALUE': 37, 'PROVEN_NON_POINTER_EXPLORED': 1}
    row = [r for r in t['rows'] if r['addr'] == '0x10bb480'][0]
    assert row['status'] == 'UNSAFE_ESCAPE' and row['deep_events'].get('ADDRESS_ESCAPE')
    assert {r['addr'] for r in t['rows'] if r['m29_region'] == 'OVERLAP_RETAINED'} == \
        {r['addr'] for r in json.loads((DEV / 'reports/m29-prov/unresolved_regions.json').read_text())['rows'] if r['region'] == 'OVERLAP_RETAINED'}


@pytest.mark.parametrize('value,expect', [(0x4CFFFF, 'OUTSIDE'), (0x4D0000, 'OVERLAP_RETAINED'), (0x5FFFFF, 'OVERLAP_RETAINED'),
                                          (0x600000, 'STOCK_COVERED_HAZARD'), (0x63FFFF, 'STOCK_COVERED_HAZARD'), (0x640000, 'OUTSIDE')])
def test_value_bordering_the_region(value, expect):
    assert R.classify(value, value + 1) == expect


# ---------------- Gate 4: ABI negative controls ----------------
def test_indirect_call_into_a_clobbering_callee_is_caught():
    """caller: movw/movt r4 = 0x100000 ; blx r3 ; ldr r0,[r4]    callee (at +0x20): mov r4,#0x500000 ; bx lr
    STRICT refuses the proof; AAPCS alone would accept it, which is exactly why AAPCS results are never promoted; the
    callee-save auditor rejects the callee."""
    from m27_tools import witness_independent as W
    from m28_tools.callee_save import Auditor
    base = 0x200000
    words = [0xE3004000, 0xE3404010, 0xE12FFF33, 0xE5940000, 0xE12FFF1E, 0, 0, 0, 0xE3A04605, 0xE12FFF1E]
    u = W.Units([('t', base, b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 32)])
    E = W.entry_set(u)
    assert W.check(u, E, base + 12, 'strict')[0] == 'UNVERIFIED:base_unknown'
    assert W.check(u, E, base + 12, 'aapcs')[0] == 'VERIFIED_NO_OVERLAP'
    ok, why = Auditor(u).check(base + 0x20)
    assert not ok and 'writes r4' in why


def test_preservation_trace_and_held_sites_unchanged():
    t = json.loads((DEV / 'reports/m29-prov/preservation/trace.json').read_text())
    assert t['violation_count'] == 0 and t['callees_compared'] == 28
    h = json.loads((DEV / 'reports/m28-prov/held_sites.json').read_text())['summary']
    assert h['promoted'] == 0 and h['sites'] == 1028


# ---------------- Gate 6: recipe EXIF ----------------
SHOT = DEV / 'reports/custom-run/m29-hb-cc-c4/DSCF0001.JPG'          # emulator JPEG of a recipe recall (C4)


def _tags(data):
    from PIL import Image
    ex = Image.open(io.BytesIO(data)).getexif()
    content = lambda d: {k: v for k, v in d.items() if k not in (0x8769, 0x8825, 0xA005)}
    return ex, content(ex), content(ex.get_ifd(0x8769)), dict(ex.get_ifd(0xA005))


def test_recipe_exif_adds_only_the_description():
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = SHOT.read_bytes()
    recipe = E.Recipe(name='C4', film_simulation='Classic Chrome')
    out = X.tag_shot(data, recipe)
    ex0, ifd0, exif0, interop0 = _tags(data)
    ex1, ifd1, exif1, interop1 = _tags(out)
    assert ifd1.pop(0x010E) == X.summary(recipe, X.room_for_text(data)) == 'FM:C4 CC DR100 AWB+0+0 H+0S+0C+0Sh+0N+0'
    assert ifd1 == ifd0 and exif1 == exif0 and interop1 == interop0          # every content tag unchanged
    assert ex1[0x8769] == ex0[0x8769] + 12                                   # pointers moved by exactly one entry
    assert out[out.index(b'\xff\xe2'):] == data[data.index(b'\xff\xe2'):]  # everything after the Exif APP1 identical
    a, b = Image.open(io.BytesIO(data)), Image.open(io.BytesIO(out))
    assert a.tobytes() == b.tobytes()


def test_recipe_exif_name_is_shortened_to_fit_and_fixed_fields_must_fit():
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = SHOT.read_bytes()
    r = E.Recipe(name='A very long recipe name for testing', film_simulation='Classic Chrome', dynamic_range='DR400',
                 white_balance='Kelvin', wb_kelvin=5600, white_balance_red=2, white_balance_blue=-3, iso=3200)
    text = _tags(X.tag_shot(data, r))[1][0x010E]
    assert len(text) == X.room_for_text(data) and text.startswith('FM:A very') and text.endswith('ISO3200')
    with pytest.raises(X.ExifError, match='does not fit'):
        X.summary(r, limit=20)


def test_stock_shot_is_unchanged_and_bad_inputs_are_refused(tmp_path):
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = SHOT.read_bytes()
    assert X.tag_shot(data, None) is data                                    # no recipe: byte-identical
    with pytest.raises(X.ExifError, match='not a JPEG'):
        X.tag_shot(b'PNG....', E.Recipe(name='x'))
    no_exif = b'\xff\xd8\xff\xdb\x00\x04\x00\x00\xff\xd9'
    with pytest.raises(X.ExifError, match='no Exif'):
        X.tag_shot(no_exif, E.Recipe(name='x'))
    with pytest.raises(X.ExifError, match='already present'):
        X.tag_shot(X.tag_shot(data, E.Recipe(name='x')), E.Recipe(name='y'))
    with pytest.raises(E.RecipeError):
        X.tag_shot(data, E.Recipe(name='x', film_simulation='Kodachrome'))
    with pytest.raises(X.ExifError, match='must be'):
        X.tag_shot(data, {'film_simulation': 'Velvia'})
    src = tmp_path / 'DSCF0001.JPG'
    src.write_bytes(data)
    with pytest.raises(X.ExifError, match='in place'):
        X.write_tagged(src, src, E.Recipe(name='x'))
    out = X.write_tagged(src, tmp_path / 'TAGGED.JPG', E.Recipe(name='x'))
    with pytest.raises(X.ExifError, match='overwrite'):
        X.write_tagged(src, out, E.Recipe(name='x'))


# ---------------- Gate 6: HIDE FILMS page model ----------------
def _card(tmp_path):
    base = json.loads((DEV / 'reports/native-recipes/base1.json').read_text())
    for path, text in base.items():
        f = tmp_path / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return tmp_path


def test_page_lists_builtin_and_card_films(tmp_path):
    from x100t_dev.hide_films_page import HideFilmsPage
    page = HideFilmsPage(_card(tmp_path))
    ids = page.ids()
    assert ids[:3] == [0, 1, 3] and ids[-3:] == [200, 201, 202] and len(ids) == 20 + 3
    assert not any(h for _, _, h in page.rows())


def test_page_toggles_persist_and_keep_recipes(tmp_path):
    from x100t_dev import recipe_editor as E
    from x100t_dev.hide_films_page import HideFilmsPage
    root = _card(tmp_path)
    before = json.loads((root / 'FUJIMOD/SETTINGS.JSN').read_text())['recipes']
    page = HideFilmsPage(root)
    page.set_hidden(12, True)
    page.toggle(202)
    page.save()
    again = HideFilmsPage(root)
    assert again.hidden == {12, 202}
    data = json.loads((root / 'FUJIMOD/SETTINGS.JSN').read_text())
    assert data['recipes'] == before and data['films'] == {'hidden': [12, 202]}
    E.CardLayout(root).save(7, 'C7.JSN', E.Recipe(name='P7'))                # the editor keeps the page's section
    assert json.loads((root / 'FUJIMOD/SETTINGS.JSN').read_text())['films'] == {'hidden': [12, 202]}
    again.toggle(12)
    again.save()
    assert HideFilmsPage(root).hidden == {202}


def test_page_refuses_invalid_edits(tmp_path):
    from x100t_dev.hide_films_page import HideFilmsPage, PageError
    root = _card(tmp_path)
    page = HideFilmsPage(root)
    for bad in (2, 19, 24, 203, 216, -1, '3', None):
        with pytest.raises(PageError):
            page.set_hidden(bad, True)
    for i in page.ids()[:-1]:
        page.set_hidden(i, True)
    with pytest.raises(PageError, match='last shown'):
        page.set_hidden(page.ids()[-1], True)
    (root / 'FUJIMOD/SETTINGS.JSN').write_text('{not json')
    with pytest.raises(PageError, match='not valid JSON'):
        HideFilmsPage(root)


def test_page_ignores_unknown_ids_already_in_the_file(tmp_path):
    from x100t_dev.hide_films_page import HideFilmsPage
    root = _card(tmp_path)
    s = json.loads((root / 'FUJIMOD/SETTINGS.JSN').read_text())
    s['films'] = {'hidden': [3, 999, 'x', True, 215]}
    (root / 'FUJIMOD/SETTINGS.JSN').write_text(json.dumps(s))
    page = HideFilmsPage(root)
    page.save()
    assert json.loads((root / 'FUJIMOD/SETTINGS.JSN').read_text())['films']['hidden'] == [3]   # only IDs on this page


def test_m30_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m29-prov/fujimod_tracker_m29.json').read_text())
    b = json.loads((PROV / 'fujimod_tracker_m30.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m30']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4}
    exif = [r for r in b['records'] if r['original_text'] == 'recipe-exif']
    assert exif and all(r['status'] == 'NOT_IMPLEMENTED' and 'Not in camera' in r['note'] for r in exif)


@pytest.mark.parametrize('writer,zero_at', [(0x930064, 0x930040), (0x931300, 0x9312d8), (0x935880, 0x935838)])
def test_field_composed_writers_start_from_zero_and_only_insert_fields(units, writer, zero_at):
    """Between mov r3,#0 and the store, r3 is only changed by bfi (bounded fields); the stored register is r3."""
    z = units.ins(zero_at)
    assert (z.mnemonic, z.op_str) == ('mov', 'r3, #0')
    for a in range(zero_at + 4, writer, 4):
        i = units.ins(a)
        if i.operands and i.operands[0].type == 1 and i.reg_name(i.operands[0].reg) == 'r3':
            assert i.mnemonic == 'bfi', hex(a)
    s = units.ins(writer)
    assert s.mnemonic == 'str' and s.reg_name(s.operands[0].reg) == 'r3'


def test_mmio_values_classified_and_all_unknown():
    m = json.loads((PROV / 'mmio_values.json').read_text())
    assert len(m['rows']) == 15 and all(r['status'] == 'UNKNOWN' for r in m['rows'])
    assert m['by_formation'] == {'FIELD_INSERTED': 1, 'RUNTIME_STRUCT_COPY': 1, 'FIELD_COMPOSED_FROM_ZERO': 3, 'TABLE_UPLOAD': 10}
