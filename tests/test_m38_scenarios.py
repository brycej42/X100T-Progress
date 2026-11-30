# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 replay tier: the custom-setting slot list's icons (EDIT/SAVE and SELECT CUSTOM SETTING), read where stock decides
them: the value each slot's lookup 0xf5a6a4(0x25, 0x193, film, 1) is given, the icon it returns, and stock's draw call
at 0x19fcc44 (row, icon). The icon must be the stored film's own (canonical) icon, hidden or not, and 0 (nothing drawn)
for a film with no row. Runs from reports/m38_tools/icon_runs.py. X100T_M38_PREFIX selects the run set: m38- (default,
after the fix) or m38-pre- (before it; those runs fail the icon tests, which is the recorded red state). No camera."""
import json
import os
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PREFIX = os.environ.get('X100T_M38_PREFIX', 'm38-')
STOCK_SLOTS = [3, 20, 15, 14, 11, 13, 1]
PROVIA, VELVIA, CARD202 = 0, 3, 26
LOOKUP_RETURNS = {0x19fc9e0 + 0x60 * slot: slot for slot in range(7)}


def run(name, prefix=None):
    r = json.loads((RUNS / ((PREFIX if prefix is None else prefix) + name) / 'run.json').read_text())
    assert r['failure'] is None
    assert len({tuple(v) for v in r['pickers'].values()}) == 1          # the four pickers carry identical rows
    return r


def slot_bytes_after(r, w):
    """The seven slot bytes SLOTS read first after the window (no slot changes between a window and that reading)."""
    return next(s['slots'] for s in r['slots'] if s['index'] > w['end'])


def windows(r):
    """Per watch window: {slot (0-6): (value, icon)} and the draws {row: icon}. The value is what stock's lookup was
    given, observed at its entry; after the fix the seven sites call the mod instead, so it is the slot byte read just
    after the window (test_lookup_value_is_the_slot_byte shows the two agree)."""
    out = []
    for w in r['row_watch']:
        values, icons, draws = {}, {}, {}
        for key in w['lookups']:
            lr, _, value, word = key.split()
            if int(lr[3:], 16) not in LOOKUP_RETURNS:      # other stock callers (e.g. 0x19ead6c in the save dialog)
                continue
            values.setdefault(LOOKUP_RETURNS[int(lr[3:], 16)], set()).add(int(value[6:]))
            assert word == 'word=1'
        for key in w['slot_icons']:
            slot, icon = key.split()
            icons.setdefault(int(slot[1:]) - 1, set()).add(int(icon[5:], 16))
        for key in w['icon_draws']:
            row, icon = key.split()
            draws.setdefault(int(row[3:]), set()).add(int(icon[5:], 16))
        if not values:
            values = {slot: {v} for slot, v in enumerate(slot_bytes_after(r, w))}
        assert all(len(v) == 1 for v in (*values.values(), *icons.values(), *draws.values()))   # one answer per slot
        assert set(values) == set(icons) == set(range(7))
        # The draw's r1 is the list's screen row (C1 at 3, then every second row): slot = (row - 3) / 2.
        assert all(row >= 3 and (row - 3) % 2 == 0 for row in draws)
        out.append(({s: (next(iter(values[s])), next(iter(icons[s]))) for s in range(7)},
                    {(row - 3) // 2: next(iter(v)) for row, v in draws.items()}))
    return out


@pytest.fixture(scope='module')
def canonical():
    """Each film's own icon, from runs where it is visible (its row present, so stock's lookup finds it)."""
    icons = {}
    for name, prefix in (('visible-velvia', 'm38-pre-'), ('visible-202-c7', 'm38-pre-'), ('hidden-velvia-change-save', 'm38-pre-')):
        for slots, _ in windows(run(name, prefix)):
            for value, icon in slots.values():
                if not (name == 'hidden-velvia-change-save' and value == VELVIA):     # Velvia is hidden there
                    assert icons.setdefault(value, icon) == icon
    assert icons[VELVIA] and icons[PROVIA] and icons[CARD202] and len({icons[VELVIA], icons[PROVIA], icons[CARD202]}) == 3
    return icons


def check(r, canonical, expect_none=()):
    for slots, draws in windows(r):
        for slot, (value, icon) in slots.items():
            want = 0 if value in expect_none else canonical[value]
            assert icon == want, 'C%d stores %d: icon %#x, its own %#x' % (slot + 1, value, icon, want)
        assert draws == {slot: icon for slot, (_, icon) in slots.items() if icon}       # drawn exactly, none for 0


SCENARIOS = ['hidden-velvia-ok', 'hidden-velvia-cancel', 'visible-velvia', 'hidden-velvia-change-save',
             'hidden-velvia-restart', 'hidden-provia', 'all-hidden', 'hidden-202-c7', 'visible-202-c7']


@pytest.mark.parametrize('name', SCENARIOS)
def test_slot_list_icon_is_the_stored_films_own(name, canonical):
    check(run(name), canonical)


def test_film_with_no_row_gets_no_icon_not_provia(canonical):
    r = run('invalid-202-c7')
    assert not r['loaded']['card_valid'] >> 2 & 1                           # 202.JSN absent: card film 202 has no row
    slots = windows(r)[0][0]
    assert slots[6] == (CARD202, 0) and 6 not in windows(r)[0][1]
    check(r, canonical, expect_none={CARD202})


def test_every_slot_and_both_lists_are_covered():
    r = run('all-hidden')
    assert len(r['row_watch']) == 2                                          # EDIT/SAVE, then SELECT
    assert all(sorted(s) == list(range(7)) for s, _ in windows(r))
    assert [v for v, _ in windows(r)[0][0].values()] == STOCK_SLOTS


def test_icon_changes_only_when_the_stored_value_changes(canonical):
    r = run('hidden-velvia-change-save')
    before, after = windows(r)[0][0], windows(r)[-1][0]
    assert before[0] == (VELVIA, canonical[VELVIA]) and after[0] == (PROVIA, canonical[PROVIA])
    assert {s: v for s, v in before.items() if s} == {s: v for s, v in after.items() if s}
    for name in ('hidden-velvia-ok', 'hidden-velvia-cancel'):
        w = windows(run(name))
        assert w[0][0] == w[1][0] and w[0][0][0] == (VELVIA, canonical[VELVIA])   # OK/Cancel on the stored film: no change


def test_slot_values_and_recall_are_unchanged():
    for name in ('hidden-velvia-ok', 'hidden-velvia-cancel', 'visible-velvia', 'all-hidden', 'hidden-velvia-restart'):
        assert all(s['slots'] == STOCK_SLOTS for s in run(name)['slots'])
    r = run('hidden-velvia-ok')
    assert r['slots'][-1]['live'] == VELVIA and r['states'][-1]['fsim'] == VELVIA            # recall applies the stored film
    assert run('hidden-velvia-restart')['slots'][0]['live'] == VELVIA                       # and survives a restart


def test_rows_stock_order_no_duplicates_and_hiding_unchanged():
    full = run('visible-velvia')['pickers']['shooting menu']
    for name in SCENARIOS + ['invalid-202-c7']:
        got = run(name)['pickers']['shooting menu']
        assert len(got) == len(set(got)) and got == [v for v in full if v in got]
    assert VELVIA not in run('hidden-velvia-cancel')['pickers']['shooting menu']
    assert run('all-hidden')['pickers']['shooting menu'] == [1]
    assert CARD202 not in run('hidden-202-c7')['pickers']['shooting menu']


def test_fix_changes_nothing_where_the_film_has_a_row():
    for name in ('visible-velvia', 'visible-202-c7'):
        assert windows(run(name, 'm38-')) == windows(run(name, 'm38-pre-'))
        assert run(name, 'm38-')['pickers'] == run(name, 'm38-pre-')['pickers']


def test_hooks_installed_on_the_seven_slot_sites():
    hooks = run('visible-velvia')['hooks']
    sites = ['0x%x' % (0x19fc9dc + 0x60 * slot) for slot in range(7)]
    assert all(hooks[s] for s in sites)


def test_lookup_value_is_the_slot_byte():
    """Before the fix the lookup's entry is observed: the value it is given is the slot byte SLOTS reads."""
    for name in SCENARIOS + ['invalid-202-c7']:
        r = run(name, 'm38-pre-')
        for w, (slots, _) in zip(r['row_watch'], windows(r)):
            assert [slots[s][0] for s in range(7)] == slot_bytes_after(r, w)


def test_after_the_fix_stock_lookup_is_not_called_from_the_slot_sites():
    for name in SCENARIOS + ['invalid-202-c7']:
        for w in run(name)['row_watch']:
            assert not any(int(k.split()[0][3:], 16) in LOOKUP_RETURNS for k in w['lookups'])


def test_pre_fix_runs_show_the_defect(canonical):
    """The red state the fix answers: stock's row-0 fallback gives a hidden stored film another film's icon."""
    hv = windows(run('hidden-velvia-ok', 'm38-pre-'))[0][0]
    assert hv[0] == (VELVIA, canonical[PROVIA])
    hp = windows(run('hidden-provia', 'm38-pre-'))[0][0]
    assert hp[0] == (PROVIA, canonical[VELVIA])                              # PROVIA hidden: row 0 is Velvia
    inv = windows(run('invalid-202-c7', 'm38-pre-'))[0][0]
    assert inv[6] == (CARD202, canonical[PROVIA])


# ---------------- recipe, card film, JPEG and EXIF on the fixed mod ----------------
def test_exchange_workflow_on_the_fixed_mod():
    a, b = run('exchange-c3'), run('exchange-restart')
    assert a['store']['iso']['result']['complete'] == 1
    assert a['slots'][-1]['live'] == CARD202 and a['slots'][-1]['slots'] == STOCK_SLOTS
    assert b['slots'][0]['live'] == CARD202 and b['states'][-1]['fsim'] == CARD202
    assert CARD202 in b['pickers']['shooting menu'] and b['photos'][0]['sha256'] == a['photos'][0]['sha256']
    assert all(a['hooks'].values()) and all(b['hooks'].values())


def test_exchange_jpeg_pixels_and_makernote_equal_m37():
    import io
    from PIL import Image
    old = (RUNS / 'm37-exchange-c3/DSCF0001.JPG').read_bytes()
    new = (RUNS / 'm38-exchange-c3/DSCF0001.JPG').read_bytes()
    io_old, io_new = Image.open(io.BytesIO(old)), Image.open(io.BytesIO(new))
    assert io_old.tobytes() == io_new.tobytes()
    ea, eb = io_old.getexif(), io_new.getexif()
    assert ea.get_ifd(0x8769)[0x927C] == eb.get_ifd(0x8769)[0x927C]
    differing = [i for i in range(min(len(old), len(new))) if old[i] != new[i]]
    assert len(old) == len(new) and len(differing) <= 3          # at most the EXIF time digits (drive timing)


def test_exif_on_the_m38_card_film_shot():
    import io
    import sys
    if str(DEV / 'src') not in sys.path:
        sys.path.insert(0, str(DEV / 'src'))
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = (RUNS / 'm38-exchange-c3/DSCF0001.JPG').read_bytes()
    tagged = X.tag_shot(data, E.Recipe(name='CARD202', film_simulation='202.JSN'))
    assert X.description(tagged) == 'FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0'
    assert X.tag_shot(tagged, E.Recipe(name='CARD202', film_simulation='202.JSN')) == tagged
    assert Image.open(io.BytesIO(data)).tobytes() == Image.open(io.BytesIO(tagged)).tobytes()
    assert X.description(X.insert_description(data, 'R' * 54)) == 'R' * 54
    with pytest.raises(X.ExifError):
        X.insert_description(data, 'R' * 55)


# ---------------- Gate 4: the power-off access violation (reported separately; not fixed) ----------------
POWER_OFF = DEV / 'reports/m38-prov/power_off.json'


def test_power_off_crash_is_deterministic_and_survives_the_icon_fix():
    d = json.loads(POWER_OFF.read_text())
    assert {c['exit'] for c in d['crash'].values()} == {'0xc0000005'} and len(d['crash']) == 6
    assert d['deterministic_pre_fix'] and d['deterministic_fixed']
    assert d['crash']['m38-crash-full']['last_row_instructions'] == d['crash']['m38-crash2-full']['last_row_instructions'] == 21179350000
    assert d['crash']['m38-crash-fixed-full']['last_row_instructions'] == 21061150000                 # with the fix: still crashes


def test_power_off_crash_needs_hidden_film_change_recall_and_shot():
    d = json.loads(POWER_OFF.read_text())
    for name in ('no-recall', 'no-shot', 'no-change', 'visible', 'control'):
        assert d['variants'][name]['exit'] == '0x00000000' and d['variants'][name]['halt']['kind'] == 'refused'


def test_power_off_crash_location_and_mod_state():
    d = json.loads(POWER_OFF.read_text())
    steps = d['last_steps']
    assert [s['core0'][0] for s in steps] == ['0x9c4c88', '0x9c4c8c', '0x92f980']      # mov r0,sl; pop {...,pc}; mov r5,r0
    assert {s['core1'][0] for s in steps} == {'0x9410e4'}                              # core 1 idle (wfi loop)
    assert len({s['ticks'] for s in steps}) == 1
    for c in d['crash'].values():
        assert c['mod_text_equal_to_build']
        assert c['store_states'] in ('not recorded', [[0, 0, 0]]) and c['card_busy_ever'] in ('not recorded', False)


def test_power_off_outcome_changed_between_m37_and_m38_without_the_mod():
    """The same drives that powered off cleanly in M37 are refused at the bus1 controller in M38, with and without the
    mod; three M38 repeats agree. Cause not identified (no input change found)."""
    h = json.loads(POWER_OFF.read_text())['m37_vs_m38_same_drive']
    assert h['m37-p1-hidden-ok']['kind'] == h['m37-p3c-change-control-halt']['kind'] == 'supply-off'
    assert {h[n]['kind'] for n in ('m38-plain-no-change', 'm38-plain-no-change-b', 'm38-plain-no-change-c', 'm38-crash-control')} == {'refused'}
    assert len({h[n]['message'] for n in h if n.startswith('m38-')}) == 1
