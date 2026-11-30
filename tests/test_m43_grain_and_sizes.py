# SPDX-License-Identifier: GPL-2.0-or-later
"""M43 host tier: IMAGE SIZE planes, native grain in the emulated camera's JPEG, stock-film controls, and the
code-buffer correction's M43 gate (X100T_M43_IMAGE_SIZES.md, X100T_M43_NATIVE_GRAIN.md). Recorded-output and static
checks; no emulator run, no camera."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import code_buffer_commit as C  # noqa: E402

PROV = DEV / 'reports/m43-prov'
RUNS = DEV / 'reports/custom-run'
PLANES = {r['run'].replace('-rerun3', ''): r for r in json.loads((PROV / 'image_planes.json').read_text())}
GRAIN = {(r['run'], r['reference']): r for r in json.loads((PROV / 'grain.json').read_text())}
EXPECTED = {'L-3x2': (4896, 3264), 'L-16x9': (4896, 2760), 'L-1x1': (3264, 3264), 'M-3x2': (3456, 2304), 'M-16x9': (3456, 1944),
            'M-1x1': (2304, 2304), 'S-3x2': (2496, 1664), 'S-16x9': (2496, 1408), 'S-1x1': (1664, 1664)}
MiB = 1 << 20


def pair(run, reference):
    return GRAIN[('m43-' + run, 'm43-' + reference)]


# ---------------- the correction ----------------
def test_gate_is_the_allocation_not_the_faulting_code():
    base, end = 0x20000000, 0x20000000 + 128 * MiB
    plan = C.decide(C.WRITE, base + 0x7c0c000, C.MEM_RESERVE, C.PAGE_EXECUTE_READWRITE, C.MEM_PRIVATE, base, end, True)
    assert plan == (base + 0x7c0c000, 0x3f4000)
    for other_size in (64 * MiB, 256 * MiB, 128 * MiB + 4096):
        assert C.decide(C.WRITE, base + other_size - 8, C.MEM_RESERVE, C.PAGE_EXECUTE_READWRITE, C.MEM_PRIVATE,
                        base, base + other_size, True) is None


def test_install_is_idempotent_and_runtime_names_both_parts():
    before = C._handler
    C.install('unused')                       # already installed by the package: no second handler
    assert C._handler is before
    runtime = C.runtime()
    assert runtime['emulator']['sha256'] == 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'
    assert re.fullmatch(r'[0-9a-f]{64}', runtime['code_buffer_commit']['sha256'])


@pytest.mark.parametrize('variant', ['visible', 'full'])
def test_shutdown_variants_complete_power_off(variant):
    run = json.loads((RUNS / f'm43-crash-fixed3-{variant}/run.json').read_text())
    assert json.loads((RUNS / f'm43-crash-fixed3-{variant}.exit').read_text())['exit_code'] == 0
    assert run['failure'] is None and run['halt']['kind'] == 'supply-off'
    assert len(run['runtime']['code_buffer_commit']['completed']) == 1
    records = [json.loads(line) for line in (RUNS / f'm43-crash-fixed3-{variant}.av.jsonl').read_text().splitlines()]
    assert records[-1]['summary']['other'] == 0


def test_the_refused_crossing_write_came_from_the_c_runtime():
    rows = [json.loads(line) for line in (RUNS / 'm43-size-S-3x2-rerun2.av.jsonl').read_text().splitlines() if line.strip()]
    crossing = [r for r in rows if r.get('commit_request_end_past_reservation')]
    sites = [r for r in rows if r.get('kind') == 'fault-site' and r['address'] == crossing[0]['address']]
    assert sites[0]['module'] == 'ucrtbase.dll'


def test_corrected_gate_completes_the_crossing_write():
    log = (RUNS / 'm43-size-S-3x2-rerun3.log').read_text(encoding='utf-8', errors='replace')
    assert log.strip().endswith('exit 0')
    assert re.search(r'code_buffer_commit: fault 0x[0-9a-f]+ in allocation 0x[0-9a-f]+ by (native|other) code', log)


# ---------------- image sizes ----------------
@pytest.mark.parametrize('label', sorted(EXPECTED))
def test_each_size_writes_its_jpeg_from_the_full_plane(label):
    row = PLANES['m43-size-' + label]
    assert (row['jpeg']['width'], row['jpeg']['height']) == EXPECTED[label]
    assert row['jpeg']['exif_color_space'] == 1
    begin = row['descriptor_at_begin']
    assert [(b['width'], b['height'], b['plane']) for b in begin] == [(4896, 3264, '0x46a0e7c0')]
    assert begin[0]['encoded'] == EXPECTED[label][0]
    assert row['ui_input_settings_word_0x64'] == {'3x2': 1, '16x9': 2, '1x1': 3}[label.split('-')[1]]


# ---------------- grain ----------------
def test_grain_changes_the_camera_jpeg_by_level():
    weak, strong = pair('grain-weak-small', 'size-L-3x2'), pair('grain-strong-small', 'size-L-3x2')
    assert 0.5 < weak['luma_diff_sd'] < strong['luma_diff_sd'] and strong['luma_diff_sd'] > 2.5 * weak['luma_diff_sd']
    for row in (weak, strong):
        assert abs(row['mean_luma_change']) < 0.2 and row['size'] == [4896, 3264] and row['pass_state']['grain_ok'] == 1


def test_large_grain_is_coarser_than_small():
    small, large = pair('grain-strong-small', 'size-L-3x2'), pair('grain-strong-large', 'size-L-3x2')
    assert large['lag1_correlation']['horizontal'] > small['lag1_correlation']['horizontal'] + 0.1


def test_grain_off_and_fixed_seed_grain_repeat_exactly():
    assert pair('size-L-3x2-repeat', 'size-L-3x2')['identical']
    assert pair('grain-strong-small-repeat', 'grain-strong-small')['identical']


@pytest.mark.parametrize('run, reference', [('grain-strong-M-16x9', 'size-M-16x9'), ('grain-strong-S-1x1', 'size-S-1x1')])
def test_grain_applies_at_other_sizes(run, reference):
    assert pair(run, reference)['luma_diff_sd'] > 2.5


def test_grain_is_luma_only_on_acros():
    row = pair('film-acros-strong', 'film-acros')
    assert row['chroma_mean_abs'] == [0.0, 0.0] and row['luma_diff_sd'] > 2.5


def test_grain_persists_over_power_off():
    assert pair('restart-shot', 'grain-strong-large')['identical']


def test_recall_applies_the_slots_grain():
    row = pair('recall-c1', 'size-L-3x2')
    assert row['fsim'] == 3 and (row['pass_state']['strength'], row['pass_state']['size']) == (3, 2)


# ---------------- films ----------------
def test_stock_films_differ_from_a_confirmed_provia_reference():
    for run, film in (('film-velvia', 3), ('film-astia', 1)):
        row = pair(run, 'size-L-3x2')
        assert (row['fsim'], row['reference_fsim']) == (film, 0) and not row['identical']
    assert pair('film-velvia', 'film-astia')['reference_fsim'] == 1


@pytest.mark.parametrize('film', ['eterna', 'acros', 'card24'])
def test_grain_and_film_are_independent(film):
    row = pair(f'film-{film}-strong', f'film-{film}')
    assert row['fsim'] == row['reference_fsim'] and abs(row['mean_luma_change']) < 0.3 and row['luma_diff_sd'] > 2.5


def test_mod_pass_refuses_descriptors_outside_the_verified_bounds():
    source = (DEV / 'mod/x100t_still_effects.c').read_text()
    assert ('if (!width || (width & 1) || width > 4896 || !height || height > 3264 || pitch < width * 2 || pitch > 9888 '
            '|| !plane || (plane & 15)) {') in source
