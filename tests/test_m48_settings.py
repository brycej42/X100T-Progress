# SPDX-License-Identifier: GPL-2.0-or-later
"""M48 host tier: clarity performance evidence, FILM EFFECTS RESET and the feature inventory (X100T_M48_PERFORMANCE.md,
X100T_M48_EXTENDED_SETTINGS.md, X100T_M48_RECIPE_EXIF.md). Source contracts and recorded-run evidence in
reports/m48-prov; no emulator run, no camera. The clarity arithmetic itself is tests/test_m48_clarity_host.py."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import custom_run, fx_menu  # noqa: E402

P = DEV / 'reports/m48-prov'


def load(name):
    return json.loads((P / name).read_text(encoding='utf-8'))


CLARITY, RESET, INVENTORY = load('compare-clarity.json'), load('reset.json'), load('feature_inventory.generated.json')


# ---------------- clarity performance ----------------
def test_every_clarity_run_is_byte_identical_to_m47():
    assert CLARITY['all_identical']
    files = [f for pair in CLARITY['pairs'] for f in pair['files'].values()]
    assert len(CLARITY['pairs']) == 8 and all(f['identical'] for f in files)
    raws = [p for p in CLARITY['pairs'] if 'DSCF0001.RAF' in p['files']]
    assert len(raws) == 2           # RAW+JPEG: the RAF (CFA samples and its preview) as well as the JPEG


@pytest.mark.parametrize('run', ['m48-clarity-plus2', 'm48-clarity-plus5', 'm48-clarity-minus3', 'm48-clarity-minus5',
                                 'm48-raw-L-3x2-clarity', 'm48-raw-S-1x1-clarity'])
def test_clarity_pass_costs_at_most_55_percent_of_m47(run):
    pair = next(p for p in CLARITY['pairs'] if p['run'] == run)
    assert pair['m48']['instructions'] <= 0.55 * pair['m47']['instructions']
    assert pair['m48']['ticks'] <= 0.55 * pair['m47']['ticks']


def test_all_effects_pass_is_cheaper_by_the_clarity_saving():
    pair = next(p for p in CLARITY['pairs'] if p['run'] == 'm48-all-effects')
    saved = pair['m47']['instructions'] - pair['m48']['instructions']
    assert 450e6 <= saved <= 550e6


def test_clarity_zero_still_skips_the_pass():
    pair = next(p for p in CLARITY['pairs'] if p['run'] == 'm48-clarity-0')
    assert pair['m48']['instructions'] <= 1_000_000


def test_scene_clarity_moves_luma_only():
    scene = CLARITY['scene']
    assert scene['chroma_max'] == 0 and 0 < scene['luma_max'] <= 80 and scene['luma_changed'] > scene['pixels'] // 2


def test_clarity_source_keeps_m47_constants():
    source = (DEV / 'mod/x100t_clarity.c').read_text()
    for text in ('#define CELL 16u', '#define CLARITY_RADIUS 4u', '#define CLARITY_GAIN 31', 'scale = amount * CLARITY_GAIN;',
                 'if (band[cx] || band[cx + 1])'):
        assert text in source


# ---------------- FILM EFFECTS RESET ----------------
def test_reset_row_follows_the_film_effects_controls():
    assert fx_menu.PAGE_ACTIONS == {'FILM EFFECTS': ('RESET',)}
    assert fx_menu.RESET_CHOICE == 'FILM EFFECTS RESET' and fx_menu.STOCK_RESET == 0xab0918 and fx_menu.RESET_SETTING == 0x56
    (label, _, items), = fx_menu.PAGES
    # M55 correction: LIGHT LEAKS is the seventh row's control; RESET stays last, within a stock page's seven rows.
    assert label == 'FILM EFFECTS' and len(items) + len(fx_menu.PAGE_ACTIONS[label]) == 7 and custom_run.PAGE_RESET_ROW == len(items)


def test_reset_dialog_wording_replaces_only_title_question_and_note():
    questions = {0x536 + slot: 'RESET FILM EFFECTS OK?' for slot in range(7)}     # CUSTOM 1-7 RESET OK?
    assert fx_menu.RESET_TEXTS == {0x535: 'FILM EFFECTS RESET', **questions, 0x53d: 'RESET SETTINGS TO DEFAULT'}
    assert not {0x53e, 0x53f, 0x540} & set(fx_menu.RESET_TEXTS)        # OK, CANCEL and the guide stay stock's


def test_reset_hooks_are_verified_stock_words():
    source = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert "CONFIRM_SLOTS = {0x138c164: (0xfddc18, 'x100t_fx_confirm_ok'), 0x138c1d4: (0xfdf5f4, 'x100t_fx_confirm_back')}" in source
    assert "raise ValueError('Confirmation handler slot %#x differs from stock' % slot)" in source
    assert "raise ValueError('Text grid draw site differs from stock')" in source


def test_reset_writes_only_the_live_effect_values():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    body = source[source.index('int x100t_fx_confirm_ok('):source.index('int x100t_fx_confirm_back(')]
    assert 'fx_settings_changed(i, 0)' in body and 'for (i = 0; i < FX_SETTING_COUNT; ++i)' in body
    assert 'sets[' not in body and 'recipe' not in body             # C1-C7 and recipes are other stores
    assert '#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}' in (DEV / 'mod/x100t_fx_settings.h').read_text()   # M82 correction (2026-12-16): + SMOOTH SKIN (three levels); M79 correction (2026-12-15): + VIGNETTE (four grades); M72 correction (2026-12-08): + half-step tone; M55-M57 corrections: + LIGHT LEAKS, FILM BORDERS, DATE STAMP; 0 is in each; M58 correction: + NEGATIVE


def test_reset_only_acts_on_our_row():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert 'if (!node || node[NODE_SETTING] != RESET_SETTING)' in source
    for handler in ('CONFIRM_OK_HANDLER', 'CONFIRM_BACK_HANDLER'):
        assert 'if (!reset_row_current()) {\n        ++x100t_fx_reset[2];\n        return ((int (*)(int, int))%s)(machine, event);' % handler in source


@pytest.mark.parametrize('check', ['cancel: chart equals all effects', 'cancel: no reset', 'cancel: dialog opened',
                                   'cancel: texts replaced', 'cancel: live values kept',
                                   'back: chart equals all effects', 'back: no reset', 'back: live values kept',
                                   'ok: chart equals effects off', 'ok: one reset', 'ok: dialog opened once', 'ok: live values all 0',
                                   'stock reset: chart equals all effects', 'stock reset: no FILM EFFECTS reset',
                                   'stock reset: live values kept', 'restart: chart equals effects off', 'restart: no reset',
                                   'restart: live values 0 before C3', 'restart: C3 restores all effects', 'restart: C3 values'])
def test_recorded_reset_behavior(check):
    assert RESET['checks'][check] is True


def test_reset_evidence_covers_every_run():
    for run in ('m48-reset-cancel', 'm48-reset-back', 'm48-reset-ok', 'm48-reset-stock', 'm48-reset-restart', 'm48-reset-restart-c3'):
        assert RESET[run] is not None


# ---------------- inventory ----------------
def test_inventory_keeps_65_entries_and_its_classes():
    assert INVENTORY['milestone'] == 'M48' and INVENTORY['total'] == 65 == len(INVENTORY['features'])
    assert sum(INVENTORY['counts'].values()) == 65
    assert INVENTORY['counts']['HARDWARE VERIFIED'] == 0


@pytest.mark.parametrize('name, status', [('CLARITY', 'EMULATOR VERIFIED'), ('RECIPE IN EXIF', 'HOST ONLY'),
                                          ('NOISE REDUCTION modes', 'BLOCKED'),
                                          ('Extended tone and color steps (half-steps; COLOR beyond ±2)', 'NOT IMPLEMENTED')])
def test_inventory_status(name, status):
    row = next(r for r in INVENTORY['features'] if r['name'] == name)
    assert row['status'] == status


def test_texture_and_smooth_skin_stay_blocked():
    rows = {r['name']: r['status'] for r in INVENTORY['features']}
    blocked = [n for n in rows if re.search(r'TEXTURE|SMOOTH SKIN', n, re.I)]
    assert blocked and all(rows[n] == 'BLOCKED' for n in blocked)
