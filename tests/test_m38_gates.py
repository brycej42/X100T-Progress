# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 host tier: the static evidence for the slot-list icon path (stock's record lookup and its row-0 fallback, the
seven slot sites and the draw that skips icon 0), the trace runs that located it, the mod fix in source and its hook
installation, the records check and the freeze comparison that separates generated outputs from input mutations.
No camera."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402

PROV = DEV / 'reports/m38-prov'
SITES = [0x19fc9dc + 0x60 * slot for slot in range(7)]


@pytest.fixture(scope='module')
def firmware():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


def ins(fw, a):
    i = fw.ins(a)
    return '%s %s' % (i.mnemonic, i.op_str)


def test_stock_lookup_falls_back_to_row_zero(firmware):
    """0xf5a6a4(menu, setting, value, word): the found index starts at 0 and stays 0 when no child key equals value;
    then record word `word` of that row is returned."""
    assert ins(firmware, 0xf5a6a4).startswith('push') and ins(firmware, 0xf5a6c4) == 'ldr r6, [r3, r0, lsl #2]'
    assert [ins(firmware, a) for a in (0xf5a7a8, 0xf5a7ac)] == ['mov ip, #0', 'mov sl, ip']             # index = 0
    assert ins(firmware, 0xf5a7dc) == 'ldr r2, [r3]' and ins(firmware, 0xf5a808) == 'ldr r2, [r3, #8]'   # key scan
    assert ins(firmware, 0xf5a830) == 'add r3, r3, sl, lsl #5'                                         # 8-word records
    assert [ins(firmware, a) for a in (0xf5a758, 0xf5a760)] == ['mov r1, #0', 'mov r1, #0']            # direct-node path too


def test_slot_list_asks_for_word_one_of_menu_0x25_and_skips_icon_zero(firmware):
    for site in SITES:
        assert ins(firmware, site) == 'bl #0xf5a6a4'
        assert [ins(firmware, site - 12), ins(firmware, site - 8), ins(firmware, site - 4)] == ['mov r0, #0x25', 'mov r1, r4', 'mov r3, #1']
    assert [ins(firmware, a) for a in (0x19fcc34, 0x19fcc38, 0x19fcc44)] == ['cmp r2, #0', 'beq #0x19fcc48', 'bl #0x19aaab0']


def test_trace_runs_locate_the_lookup():
    for name, c1 in (('m38-trace-hidden-velvia', 0), ('m38-trace-visible-velvia', 1)):
        r = json.loads((PROV / 'trace1' / name / 'run.json').read_text())
        w = r['row_watch'][0]
        assert {k.split()[1] for k in w['reads']['0xf5a838']['where']} == {'t1'}       # one picker table's records
        rows = {int(k.split()[2][3:]) for k in w['reads']['0xf5a838']['where']}
        assert c1 in rows                                                       # C1's record: row 0 (fallback) or Velvia's row 1
    later = json.loads((DEV / 'reports/custom-run/m38-trace-hidden-velvia/run.json').read_text())
    assert sorted(later['row_watch'][0]['lookups']) == sorted(
        'lr=%#x menu=0x25 value=%d word=1' % (site + 4, v) for site, v in zip(SITES, [3, 20, 15, 14, 11, 13, 1]))
    select = json.loads((DEV / 'reports/custom-run/m38-trace-select-hidden-velvia/run.json').read_text())
    assert sorted(select['row_watch'][0]['lookups']) == sorted(later['row_watch'][0]['lookups'])       # same sites in SELECT


def test_fix_in_source():
    rec = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    body = re.search(r'unsigned int x100t_fx_slot_icon\(int menu, int setting, int value, int word\)\n\{(.*?)\n\}', rec, re.S).group(1)
    assert 'pristine_records[t][i * RECORD_WORDS + word]' in body and 'x100t_film_card_valid' in body
    assert 'table->rows[(value - CARD_FIRST_VALUE) * RECORD_WORDS + word]' in body
    assert body.count('return ((lookup)MENU_RECORD_LOOKUP)(menu, setting, value, word);') == 2      # anything else: stock
    assert re.search(r'\n        return 0;\n    \}', body)                                          # no row: no icon
    assert 'publish' not in body and 'hidden' not in body.replace('hidden or not', '')              # rows untouched
    se = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert "for site in SLOT_ICON_SITES:" in se and "bl(site, MENU_RECORD_LOOKUP)" in se and "symbols['x100t_fx_slot_icon']" in se


# M47's documented recipe-parser changes (X100T_M47_ADVANCED_EFFECTS.md §7), each as (M47 text, earlier text). The pin
# below undoes exactly these, each present exactly once, so any other change to the file still fails.
M47_RECIPE_HUNKS = (
    (" * plus halation_strength, halation_color and halation_size (M47), which that schema does not have. clarity is the\n"
     " * schema's integer -5..+5 (M47: applied; earlier bodies accepted only 0). A slot's recipe supplies its",
     " * plus halation_strength and halation_color, which that schema does not have yet. A slot's recipe supplies its"),
    ("\n/* M47: seven effect values make a recipe 38 bytes; the array lives at STATE + 0x2400 (still_effects.py). */\n"
     "_Static_assert(sizeof(struct fx_recipe) == 38, \"recipe layout read by still_effects.store\");", ""),
    ('static const struct choice strengths[] = { {"Off", 0}, {"Weak", 1}, {"Medium", 2}, {"Strong", 3}, {"Ultra", 4}, {0, 0} };\n'
     "/* M47: a recipe without halation_size keeps REALISTIC, the spread every earlier recipe produced. */\n"
     'static const struct choice spreads[] = { {"Realistic", 0}, {"Medium", 1}, {"Large", 2}, {0, 0} };',
     'static const struct choice strengths[] = { {"Off", 0}, {"Weak", 1}, {"Medium", 2}, {"Strong", 3}, {0, 0} };'),
    ('    {"color_chrome_effect", levels, FX_CHROME_EFFECT}, {"color_chrome_fx_blue", levels, FX_CHROME_BLUE},\n'
     '    {"halation_size", spreads, FX_HALATION_SIZE}, {0, 0, 0}',
     '    {"color_chrome_effect", levels, FX_CHROME_EFFECT}, {"color_chrome_fx_blue", levels, FX_CHROME_BLUE}, {0, 0, 0}'),
    ('        if (exact(key, "d_range_priority")) {\n'
     '            if (!(value->type == JSMN_STRING && exact(value, "Off")))\n'
     '                return 0;\n'
     '            continue;\n'
     '        }\n'
     '        if (exact(key, "clarity")) {\n'
     '            if (!read_int(value, &number) || number < -5 || number > 5)\n'
     '                return 0;\n'
     '            candidate->values[FX_CLARITY] = (unsigned char)(number >= 0 ? number : 5 - number);\n'
     '            found = 1;\n',
     '        if (exact(key, "d_range_priority") || exact(key, "clarity")) {\n'
     '            int neutral = exact(key, "clarity") ? read_int(value, &number) && number == 0 : value->type == JSMN_STRING && exact(value, "Off");\n'
     '            if (!neutral)\n'
     '                return 0;\n'),
)


def test_m37_mod_unchanged_except_the_fix():
    old = (PROV / 'x100t_fx_recipes.c.m37').read_text()
    new = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    for m47, earlier in M47_RECIPE_HUNKS:
        assert new.count(m47) == 1
        new = new.replace(m47, earlier)
    start = new.index('\n/* M38 fix: the custom-setting slot lists')
    end = new.index('\n}\n', new.index('unsigned int x100t_fx_slot_icon')) + 3
    assert new[:start] + new[end:] == old


def test_records_check():
    d = json.loads((PROV / 'baseline/records_check.json').read_text())
    assert d['m37-end']['entries'] == 559 and d['m37-end']['mismatches'] == ['src/x100t_dev/still_effects.py']
    assert d['m37_mismatch_pre_change_copy_equals_seal'] and d['older_mismatches_accounted']
    assert d['firmware_sha256'] == '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'


def test_freeze_compare_separates_generated_outputs(tmp_path, capsys):
    from m38_tools.freeze_compare import main
    out = tmp_path / 'run'
    out.mkdir()
    prefix = out.as_posix() + '/'
    (out / 'freeze-before.json').write_text(json.dumps({'a.py': '1', 'b.md': '2'}))
    (out / 'freeze-after.json').write_text(json.dumps({'a.py': '1', 'b.md': '3', prefix + 'pytest.log': 'x'}))
    main(out)
    text = capsys.readouterr().out
    assert 'differences 2' in text and 'generated outputs (run output directory %s): 1 pytest.log' % prefix in text
    assert 'input mutations 1 b.md' in text


def test_baseline_regression_recorded():
    times = (PROV / 'baseline/pytest.times').read_text()
    assert 'exit 0' in times
    assert '2039 passed' in (PROV / 'baseline/pytest.log').read_text().splitlines()[-1]
    assert 'input mutations 0' in (PROV / 'baseline/freeze-compare.txt').read_text()
