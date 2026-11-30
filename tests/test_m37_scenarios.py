# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 replay tier: custom picker confirmation, save, recall and restart (SLOTS reads stock profile bytes: live set at
0xc97ae4+0xf7, slots C1-C7 at 0xc97ae4+slot*0x100+0xf5a), the slot-list icon defect, the flash-site trace and ledger,
and the Fn1 movie refusal. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m37-prov'
STOCK_SLOTS = [3, 20, 15, 14, 11, 13, 1]          # build7: C1 Velvia ... C7 Astia; live film Astia (1)
VELVIA, PROVIA, ASTIA, CARD202 = 3, 0, 1, 26


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    assert len({tuple(v) for v in r['pickers'].values()}) == 1
    return r


def slots(r):
    return [(s['live'], s['slots']) for s in r['slots']]


@pytest.mark.parametrize('name', ['m37-c1-ok', 'm37-c1-cancel', 'm37-p1-hidden-ok', 'm37-nohidden-c1', 'm37-allhidden-c1'])
def test_ok_or_cancel_on_the_stored_film_never_changes_the_slot(name):
    r = run(name)
    assert all(s == STOCK_SLOTS for _, s in slots(r))


def test_edit_copies_the_slot_into_the_live_set_and_leaving_restores_it():
    r = run('m37-p1-hidden-ok')
    live = [l for l, _ in slots(r)]
    assert live[0] == ASTIA and live[1] == VELVIA and live[4] == ASTIA        # entry -> 3; leaving -> 1


def test_recall_applies_the_stored_hidden_film_and_its_row_follows():
    r = run('m37-p1-hidden-ok')
    assert slots(r)[-1][0] == VELVIA and r['states'][-1]['fsim'] == VELVIA
    assert r['pickers']['shooting menu'].count(VELVIA) == 1


def test_restart_keeps_slot_and_live_film():
    r = run('m37-p2-restart')
    assert slots(r)[0] == (VELVIA, STOCK_SLOTS) and slots(r)[-1] == (VELVIA, STOCK_SLOTS)


def test_change_commits_only_at_the_save_dialog():
    r = run('m37-p5-c7-card202')
    s = slots(r)
    pre = [x for x in s if x[0] == CARD202]
    assert pre and all(sl[6] == ASTIA for _, sl in pre)                     # picked, not yet committed
    assert s[-1][1][6] == CARD202 and s[-1][0] == ASTIA                     # committed by OK; live restored


def test_hidden_card_film_stored_in_a_slot():
    r = run('m37-p6-hidden-card202')
    s = slots(r)
    assert s[0][1][6] == CARD202                                            # persisted across the restart
    assert all(sl[6] == CARD202 for _, sl in s)                             # OK on the stored film keeps it
    assert s[-1][0] == CARD202 and r['states'][-1]['fsim'] == CARD202       # recall applies it
    assert CARD202 in r['pickers']['shooting menu']


def test_all_hidden_keeps_only_relevant_rows():
    assert run('m37-allhidden-c1')['pickers']['shooting menu'] == [ASTIA]


def test_rows_stock_order_no_duplicates():
    full = run('m37-nohidden-c1')['pickers']['shooting menu']
    for name in ('m37-p1-hidden-ok', 'm37-p2-restart', 'm37-p6-hidden-card202', 'm37-allhidden-c1'):
        got = run(name)['pickers']['shooting menu']
        assert len(got) == len(set(got)) and got == [v for v in full if v in got]


def test_known_defect_slot_list_icon_for_a_hidden_stored_film():
    """M37 finding (not fixed; a design decision): with Velvia hidden, the EDIT/SAVE slot list shows CUSTOM 1 with the
    PROVIA icon although C1 stores Velvia (screenshot drive-25 of m37-c1-ok). The slot byte is intact."""
    r = run('m37-c1-ok')
    assert all(sl[0] == VELVIA for _, sl in slots(r))
    assert (RUNS / 'm37-c1-ok/drive-25-panel.png').exists()


def test_change_run_without_answering_the_dialog_cannot_leave():
    log = (RUNS / 'm37-c1-change.log').read_text()
    assert 'Stock menu did not close' in log


# ---------------- Gate 3 ----------------
def test_f03_r4_preserved_and_indirect_targets_audited():
    t = json.loads((PROV / 'flash-trace/trace.json').read_text())
    assert t['failure'] is None
    assert {f['r4'] for f in t['f03']} == {'0x449c4000'} and {f['pc'] for f in t['f03']} == {'0x94d3a4', '0x94d3c0'}
    assert set(t['indirect_targets']) == {'0x9c52b4', '0x9c52c0'}           # 0x415a0 never reached
    audit = (PROV / 'f03_target_audit.txt').read_text()
    for target in ('0x412c0', '0xd1190', '0x41190'):
        assert target in t['indirect_targets']['0x9c52b4'] or target in t['indirect_targets']['0x9c52c0']
        assert '%s (True, \'ok\')' % target in audit


def test_flash_ledger_m37():
    d = json.loads((PROV / 'flash_ledger_m37.json').read_text())
    assert d['counts'] == {'CONDITIONAL_BOUND': 7, 'OBSERVED_OUTSIDE': 1, 'UNKNOWN': 2}
    assert d['proven_bounded'] == 0 and d['strictly_unknown_unchanged'] == 10
    by = {s['id']: s for s in d['sites']}
    assert by['F05']['bound'] == '[0x1980000, 0x1f40000)' and by['F11']['category'] == 'UNKNOWN'


def test_observed_destinations_match():
    t = json.loads((PROV / 'flash-trace/trace.json').read_text())
    assert t['reader_hits']['0x94d4e0'][0]['r2'] == '0x1980000' and t['reader_hits']['0x94d4e0'][0]['r1'] == '0x2e'
    assert t['reader_hits']['0x94d808'][0]['r2'] == '0x42068000'


# ---------------- Gate 4 ----------------
def test_fn1_movie_refuses_at_the_scaler_before_any_warp_write():
    d = json.loads((PROV / 'movie-fn1/fn1_movie.json').read_text())
    assert d['failure'] == 'NativeError: scaler zero-chroma validity tags are unsupported'
    assert [o['block'] for o in d['block_order']] == ['scaler'] and d['warp_registers'] == {}
    assert d['scaler_starts'][-1] == {'index': 22, 'value': 1, 'pc': '0x9398a4'}
    z = d['scaler_source_zero_chroma']
    assert z['pairs'] == z['zero_pairs'] == 146880


# ---------------- change, commit, persistence, and the power-off crash ----------------
def test_changing_to_a_visible_film_commits_at_the_dialog_and_recalls():
    r = run('m37-p3b-change-nohalt')
    s = slots(r)
    picked = [x for x in s if x[0] == PROVIA and x[1][0] == VELVIA]
    assert picked                                                       # PROVIA chosen, C1 still Velvia until the dialog
    assert s[-1] == (PROVIA, [PROVIA] + STOCK_SLOTS[1:])                # committed; recall applies it
    assert VELVIA not in r['pickers']['shooting menu']                  # hidden and no longer relevant: its row is gone


def test_no_mod_control_takes_the_same_states_and_powers_off():
    c = json.loads((RUNS / 'm37-p3c-change-control-halt/run.json').read_text())
    m = run('m37-p3b-change-nohalt')
    assert [(x['live'], x['slots']) for x in c['slots']] == slots(m)
    assert c['halt']['kind'] == 'supply-off'


@pytest.mark.parametrize('name,live_at_boot', [('m37-p4b-restart-from-nohalt', ASTIA), ('m37-p4c-restart-from-control-halt', PROVIA)])
def test_slot_commit_persists_across_restart(name, live_at_boot):
    r = run(name)
    s = slots(r)
    assert s[0][1][0] == PROVIA and s[0][0] == live_at_boot     # the slot reached NAND at commit; the live film only at power-off
    assert s[-1][0] == PROVIA


def test_power_off_crash_needs_the_mod():
    d = json.loads((PROV / 'halt_crash.json').read_text())
    assert d['with_mod']['exit_code'] == 3221225477 and d['with_mod']['identical_logs']
    assert d['without_mod']['halt']['kind'] == 'supply-off'


# ---------------- Gate 5: host-to-emulator workflow ----------------
def test_exchange_card_recipe_state_slots_and_restart():
    a, b = run('m37-exchange-c3'), run('m37-exchange-restart')
    assert a['store']['iso']['result']['complete'] == 1 and a['halt']['kind'] == 'supply-off'
    assert a['slots'][-1]['live'] == CARD202 and a['slots'][-1]['slots'] == STOCK_SLOTS     # a recipe recall leaves the slots alone
    assert b['slots'][0]['live'] == CARD202 and b['states'][-1]['fsim'] == CARD202
    assert CARD202 in b['pickers']['shooting menu'] and b['photos'][0]['sha256'] == a['photos'][0]['sha256']


def test_exchange_jpeg_differs_from_m36_only_in_the_three_timestamps():
    import io
    from PIL import Image
    a = (RUNS / 'm36-exchange-c3/DSCF0001.JPG').read_bytes()
    b = (RUNS / 'm37-exchange-c3/DSCF0001.JPG').read_bytes()
    assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 3
    ia, ib = Image.open(io.BytesIO(a)), Image.open(io.BytesIO(b))
    assert ia.tobytes() == ib.tobytes()
    ea, eb = ia.getexif(), ib.getexif()
    assert {k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k)} == {0x0132}
    xa, xb = ea.get_ifd(0x8769), eb.get_ifd(0x8769)
    assert {k for k in set(xa) | set(xb) if xa.get(k) != xb.get(k)} == {0x9003, 0x9004}


def test_exif_on_the_m37_card_film_shot():
    import io
    import sys
    if str(DEV / 'src') not in sys.path:
        sys.path.insert(0, str(DEV / 'src'))
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = (RUNS / 'm37-exchange-c3/DSCF0001.JPG').read_bytes()
    r = E.Recipe(name='CARD202', film_simulation='202.JSN')
    tagged = X.tag_shot(data, r)
    assert X.description(tagged) == 'FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0'
    assert X.tag_shot(tagged, r) == tagged
    assert Image.open(io.BytesIO(data)).tobytes() == Image.open(io.BytesIO(tagged)).tobytes()
    ex = lambda d: Image.open(io.BytesIO(d)).getexif()
    assert ex(data).get_ifd(0x8769)[0x927C] == ex(tagged).get_ifd(0x8769)[0x927C] and ex(data)[0x0132] == ex(tagged)[0x0132]
    assert X.description(X.insert_description(data, 'R' * 54)) == 'R' * 54
    with pytest.raises(X.ExifError):
        X.insert_description(data, 'R' * 55)
